from pathlib import Path
from app.config.defaults import default_settings
from app.pipeline.state import ProjectStateManager
from app.schemas.models import StepStatus, ScriptPackage, SceneManifest
from app.utilities.files import safe_write_json, read_json
from app.agents.content import ContentExtractionAgent
from app.agents.script import ResearchFactCheckingAgent, ScriptwritingAgent, ScriptCriticAgent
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
    def create_project(self, title, **kw): return self.manager.create(title, **kw)
    def build(self, project: Path|None=None, title: str|None=None, text: str|None=None, url: str|None=None, dry_run=False, render=False):
        if project: project=Path(project); state=self.manager.load(project)
        else: project,state=self.create_project(title or url or 'Untitled Chef Scott Video')
        content=ContentExtractionAgent().extract(text=text, url=url, title=state.config.title); safe_write_json(project/'source'/'content.json',content.model_dump()); self.manager.mark(project,state,'content_extraction',StepStatus.complete)
        research=ResearchFactCheckingAgent().review(content); safe_write_json(project/'research'/'fact-check.json',research); self.manager.mark(project,state,'research',StepStatus.complete)
        script=ScriptwritingAgent().write(content,state.config.target_duration,self.settings.outro_text); safe_write_json(project/'scripts'/'script.json',script.model_dump()); self.manager.mark(project,state,'scriptwriting',StepStatus.complete)
        critique=ScriptCriticAgent().critique(script,self.settings.quality_threshold); safe_write_json(project/'scripts'/'critique.json',critique); self.manager.mark(project,state,'script_critic',StepStatus.complete)
        manifest=StoryboardDirectorAgent().create(state.config.project_id,script); safe_write_json(project/'storyboard'/'scene-manifest.json',manifest.model_dump()); self.manager.mark(project,state,'storyboard',StepStatus.complete)
        cost=CostControlAgent(self.settings.paid_provider_budget); manifest,assets=VisualAssetAgent([PexelsStockProvider(),PixabayStockProvider()], cost).acquire(project,manifest,dry_run=dry_run); safe_write_json(project/'storyboard'/'scene-manifest.json',manifest.model_dump()); self.manager.mark(project,state,'visual_assets',StepStatus.complete)
        narration=NarrationAgent(KokoroTTSProvider()).generate(project,script,self.settings.default_narration_voice); safe_write_json(project/'narration'/'timings.json',narration); self.manager.mark(project,state,'narration',StepStatus.complete)
        audio=AudioDirectorAgent().mix(project,narration); self.manager.mark(project,state,'audio',StepStatus.complete,audio)
        subs=SubtitleAgent().generate(project,narration); self.manager.mark(project,state,'subtitles',StepStatus.complete,subs['srt'])
        license_report=LicensingAgent().audit(project,assets); self.manager.mark(project,state,'licensing',StepStatus.complete)
        SEO=SEOPublishingAgent().generate(project,script,content.source_url); ThumbnailAgent().create(project,script.title); ShortFormAdaptationAgent().adapt(project,manifest)
        renderer=FFmpegRenderer(self.settings.frame_rate); out=project/'renders'/'landscape.mp4'; cmd=renderer.build_landscape_command(project, min(state.config.target_duration, script.total_estimated_seconds), out); renderer.save_command(project,'landscape',cmd)
        if render and not dry_run: renderer.render(cmd); state.outputs['landscape_render']=str(out)
        qc=QualityControlAgent().inspect(project,out,license_report); ProjectReportAgent().report(project,state); self.manager.save(project,state)
        return project
