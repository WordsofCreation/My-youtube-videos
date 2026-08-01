import argparse
from pathlib import Path
from app.agents.director import ProjectDirectorAgent
from app.agents.media import VisualAssetAgent, CostControlAgent, ManualAssetReplacementAgent
from app.providers.stock import PexelsStockProvider, PixabayStockProvider
from app.utilities.files import read_json, safe_write_json
from app.schemas.models import SceneManifest, Scene
from app.agents.post import ShortFormAdaptationAgent, ThumbnailAgent, QualityControlAgent
from app.agents.audio_quality import AudioQualityAgent
from app.agents.revision import RevisionAgent
from app.rendering.ffmpeg import FFmpegRenderer

def add_common(x):
    x.add_argument('--dry-run',action='store_true'); x.add_argument('--resume',action='store_true'); x.add_argument('--force',action='store_true'); x.add_argument('--skip-approval',action='store_true'); x.add_argument('--max-scenes',type=int); x.add_argument('--no-download',action='store_true'); x.add_argument('--no-narration',action='store_true'); x.add_argument('--no-subtitles',action='store_true'); x.add_argument('--verbose',action='store_true')
def load_manifest(project):
    data=read_json(Path(project)/'storyboard'/'scene-manifest.json')
    data['scenes']=[Scene(**x) if isinstance(x,dict) else x for x in data.get('scenes',[])]
    return SceneManifest.model_validate(data)
def main():
    p=argparse.ArgumentParser(prog='python -m app'); sub=p.add_subparsers(dest='cmd',required=True)
    c=sub.add_parser('create-project'); c.add_argument('--title',required=True); c.add_argument('--script'); c.add_argument('--duration',type=int,default=300); c.add_argument('--automatic',action='store_true')
    for name in ['build-video','plan-scenes','fetch-assets','generate-narration','generate-subtitles','render','qc']:
        x=sub.add_parser(name); x.add_argument('--project'); x.add_argument('--title'); x.add_argument('--script'); x.add_argument('--text'); add_common(x); x.add_argument('--render',action='store_true') if name=='build-video' else None
    a=sub.add_parser('approve'); a.add_argument('--project',required=True); a.add_argument('--stage',required=True)
    sub.add_parser('report').add_argument('--project',required=True)
    x=sub.add_parser('dashboard'); x.add_argument('--project',required=True); x.add_argument('--host',default='127.0.0.1'); x.add_argument('--port',type=int,default=8765)
    x=sub.add_parser('generate-candidates'); x.add_argument('--project',required=True); x.add_argument('--max-candidates',type=int,default=5); x.add_argument('--no-download',action='store_true')
    x=sub.add_parser('build-short'); x.add_argument('--project',required=True); x.add_argument('--candidate',type=int,default=1); x.add_argument('--render',action='store_true')
    x=sub.add_parser('build-thumbnails'); x.add_argument('--project',required=True)
    x=sub.add_parser('audio-qc'); x.add_argument('--project',required=True)
    x=sub.add_parser('approve-asset'); x.add_argument('--project',required=True); x.add_argument('--scene',type=int,required=True); x.add_argument('--candidate',required=True)
    x=sub.add_parser('replace-asset'); x.add_argument('--project',required=True); x.add_argument('--scene',type=int,required=True); x.add_argument('--file',required=True); x.add_argument('--creator',default=''); x.add_argument('--source',default=''); x.add_argument('--license',default='')
    x=sub.add_parser('revise-scene'); x.add_argument('--project',required=True); x.add_argument('--scene',type=int,required=True); x.add_argument('--new-query',required=True)
    x=sub.add_parser('rerender'); x.add_argument('--project',required=True); x.add_argument('--from-scene',type=int,default=1); x.add_argument('--render',action='store_true')
    ns=p.parse_args(); d=ProjectDirectorAgent()
    if ns.cmd=='create-project': path,_=d.create_project(ns.title,script=ns.script,target_duration=ns.duration,automatic=ns.automatic); print(path)
    elif ns.cmd=='approve': print(d.approve(ns.project,ns.stage))
    elif ns.cmd=='report': print((Path(ns.project)/'reports'/'production-report.json').read_text())
    elif ns.cmd=='dashboard':
        from app.dashboard import serve; serve(Path(ns.project),ns.host,ns.port)
    elif ns.cmd=='generate-candidates':
        project=Path(ns.project); manifest=load_manifest(project); manifest,assets=VisualAssetAgent([PexelsStockProvider(),PixabayStockProvider()],CostControlAgent(),ns.max_candidates).acquire(project,manifest,no_download=ns.no_download); safe_write_json(project/'storyboard'/'scene-manifest.json',manifest.model_dump(mode='json')); print(project/'metadata'/'asset-candidates.json')
    elif ns.cmd=='build-short':
        project=Path(ns.project); manifest=load_manifest(project); data=ShortFormAdaptationAgent().adapt(project,manifest); cmd=FFmpegRenderer().build_short_command(project,data['candidates'][ns.candidate-1]['target_duration_seconds'],project/'renders'/f'short-candidate-{ns.candidate}.mp4'); FFmpegRenderer().save_command(project,f'short-candidate-{ns.candidate}',cmd); 
        if ns.render: FFmpegRenderer().render(cmd,project/'logs'/f'ffmpeg-short-{ns.candidate}.log')
        print(project/'shorts'/f'short-candidate-{ns.candidate}.json')
    elif ns.cmd=='build-thumbnails': print(ThumbnailAgent().create(Path(ns.project),'Apple Crisp for 50')['final_approved_thumbnail'])
    elif ns.cmd=='audio-qc':
        project=Path(ns.project); n=read_json(project/'narration'/'timings.json') if (project/'narration'/'timings.json').exists() else {}; print(AudioQualityAgent().inspect(project,n.get('narration_file',''),n.get('duration',0)))
    elif ns.cmd=='approve-asset':
        project=Path(ns.project); out=project/'approvals'/f'asset-scene-{ns.scene}.json'; safe_write_json(out,{'candidate_id':ns.candidate,'approved':True}); RevisionAgent().invalidate(project,'asset',ns.scene); print(out)
    elif ns.cmd=='replace-asset': print(ManualAssetReplacementAgent().replace(Path(ns.project),ns.scene,Path(ns.file),ns.creator,ns.source,ns.license).candidate_id)
    elif ns.cmd=='revise-scene': print(RevisionAgent().revise_scene_query(Path(ns.project),ns.scene,ns.new_query))
    elif ns.cmd=='rerender': print(RevisionAgent().invalidate(Path(ns.project),'asset',ns.from_scene))
    else:
        print(d.build(Path(ns.project) if ns.project else None,title=getattr(ns,'title',None),text=getattr(ns,'text',None),script_path=getattr(ns,'script',None),dry_run=ns.dry_run,render=(ns.cmd=='render' or getattr(ns,'render',False)),skip_approval=ns.skip_approval,max_scenes=ns.max_scenes,no_download=ns.no_download,no_narration=ns.no_narration,no_subtitles=ns.no_subtitles,resume=ns.resume,force=ns.force))
if __name__=='__main__': main()
