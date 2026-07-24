from pathlib import Path
from app.config.defaults import default_settings
from app.pipeline.state import ProjectStateManager
from app.schemas.models import StepStatus, ScriptPackage, SceneManifest
from app.utilities.files import safe_write_json, read_json
from app.agents.content import ContentExtractionAgent
from app.agents.script import ResearchFactCheckingAgent, ScriptwritingAgent, ScriptCriticAgent, load_script_input
from app.agents.storyboard import StoryboardDirectorAgent
from app.agents.media import VisualAssetAgent, LicensingAgent, CostControlAgent
from app.agents.narration import NarrationAgent, AudioDirectorAgent
from app.agents.subtitles import SubtitleAgent
from app.agents.post import ShortFormAdaptationAgent, ThumbnailAgent, SEOPublishingAgent, QualityControlAgent, ProjectReportAgent
from app.providers.stock import PexelsStockProvider, PixabayStockProvider
from app.providers.local import KokoroTTSProvider
from app.rendering.ffmpeg import FFmpegRenderer
class ProjectDirectorAgent:
    def __init__(self): self.settings=default_settings(); self.manager=ProjectStateManager()
    def create_project(self,title,script=None,**kw): return self.manager.create(title,source_type='script' if script else '',source_path=str(script or ''),**kw)
    def approve(self,project,stage):
        project=Path(project); state=self.manager.load(project); (project/'approvals'/f'{stage}.approved').write_text('approved\n',encoding='utf-8'); state.approvals[stage]=True; self.manager.mark(project,state,f'approval_{stage}',StepStatus.approved); return project/'approvals'/f'{stage}.approved'
    def build(self,project=None,title=None,text=None,url=None,script_path=None,dry_run=False,render=False,skip_approval=False,max_scenes=None,no_download=False,no_narration=False,no_subtitles=False,resume=False,force=False):
        if project: project=Path(project); state=self.manager.load(project)
        else: project,state=self.create_project(title or 'How to Make Apple Crisp for 50 People',script=script_path,force=force)
        content=ContentExtractionAgent().extract(text=text,url=url,title=state.config.title); safe_write_json(project/'source'/'content.json',content.model_dump()); self.manager.mark(project,state,'content_extraction',StepStatus.complete,project/'source'/'content.json')
        research=ResearchFactCheckingAgent().review(content); safe_write_json(project/'research'/'fact-check.json',research); self.manager.mark(project,state,'research',StepStatus.complete)
        if script_path or text:
            script=load_script_input(script_path,text,state.config.title,target=state.config.target_duration)
        else: script=ScriptwritingAgent().write(content,state.config.target_duration,self.settings.outro_text)
        safe_write_json(project/'scripts'/'script.json',script.model_dump()); self.manager.mark(project,state,'script',StepStatus.complete,project/'scripts'/'script.json')
        safe_write_json(project/'scripts'/'critique.json',ScriptCriticAgent().critique(script,self.settings.quality_threshold)); self.manager.mark(project,state,'script_critic',StepStatus.complete)
        manifest=StoryboardDirectorAgent().create(state.config.project_id,script)
        if max_scenes: manifest.scenes=manifest.scenes[:max_scenes]
        safe_write_json(project/'storyboard'/'scene-manifest.json',manifest.model_dump()); self.manager.mark(project,state,'storyboard',StepStatus.complete,project/'storyboard'/'scene-manifest.json')
        cost=CostControlAgent(self.settings.paid_provider_budget); manifest,assets=VisualAssetAgent([PexelsStockProvider(),PixabayStockProvider()],cost).acquire(project,manifest,dry_run=dry_run,no_download=no_download); safe_write_json(project/'storyboard'/'scene-manifest.json',manifest.model_dump()); self.manager.mark(project,state,'visual_assets',StepStatus.complete)
        if no_narration: narration={'segments':[],'duration':manifest.total_duration_seconds,'narration_file':''}
        else: narration=NarrationAgent(KokoroTTSProvider()).generate(project,script,self.settings.default_narration_voice)
        self.manager.mark(project,state,'narration',StepStatus.complete,narration.get('narration_file'))
        # sync durations proportionally
        if manifest.scenes and narration.get('duration'):
            total=sum(s.duration for s in manifest.scenes); scale=narration['duration']/total if total else 1; t=0
            for s in manifest.scenes: s.duration=round(max(5,min(18,s.duration*scale)),3); s.estimated_duration_seconds=s.duration; s.start_time=round(t,3); t+=s.duration
            safe_write_json(project/'storyboard'/'scene-manifest-synced.json',manifest.model_dump())
        audio=AudioDirectorAgent().mix(project,narration); self.manager.mark(project,state,'audio',StepStatus.complete,audio)
        subs={'srt':'','vtt':'','json':''} if no_subtitles else SubtitleAgent().generate(project,narration); self.manager.mark(project,state,'subtitles',StepStatus.complete,subs.get('srt'))
        license_report=LicensingAgent().audit(project,assets); self.manager.mark(project,state,'licensing',StepStatus.complete,project/'reports'/'license-report.json')
        SEOPublishingAgent().generate(project,script,content.source_url); ThumbnailAgent().create(project,script.title); ShortFormAdaptationAgent().adapt(project,manifest)
        renderer=FFmpegRenderer(self.settings.frame_rate); out=project/'renders'/'landscape.mp4'; cmd=renderer.build_landscape_command(project,narration.get('duration') or state.config.target_duration,out,narration.get('narration_file'),subs.get('srt')); renderer.save_command(project,'landscape',cmd)
        if render and not dry_run:
            try: renderer.render(cmd,project/'logs'/'ffmpeg-landscape.log'); state.outputs['landscape_render']=str(out); self.manager.mark(project,state,'render',StepStatus.complete,out)
            except Exception as e: self.manager.mark(project,state,'render',StepStatus.failed,error=e)
        qc=QualityControlAgent().inspect(project,out,license_report,narration,manifest,subs.get('srt')); self.manager.mark(project,state,'qc',StepStatus.complete,project/'reports'/'qc-report.json')
        ProjectReportAgent().report(project,state,script,narration,manifest,assets,qc,license_report); self.manager.mark(project,state,'production_report',StepStatus.complete,project/'reports'/'production-report.json')
        return project
