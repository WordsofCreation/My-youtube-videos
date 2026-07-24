import argparse
from pathlib import Path
from app.agents.director import ProjectDirectorAgent
def add_common(x):
    x.add_argument('--dry-run',action='store_true'); x.add_argument('--resume',action='store_true'); x.add_argument('--force',action='store_true'); x.add_argument('--skip-approval',action='store_true'); x.add_argument('--max-scenes',type=int); x.add_argument('--no-download',action='store_true'); x.add_argument('--no-narration',action='store_true'); x.add_argument('--no-subtitles',action='store_true'); x.add_argument('--verbose',action='store_true')
def main():
    p=argparse.ArgumentParser(prog='python -m app'); sub=p.add_subparsers(dest='cmd',required=True)
    c=sub.add_parser('create-project'); c.add_argument('--title',required=True); c.add_argument('--script'); c.add_argument('--duration',type=int,default=300); c.add_argument('--automatic',action='store_true')
    for name in ['build-video','plan-scenes','fetch-assets','generate-narration','generate-subtitles','render','qc']:
        x=sub.add_parser(name); x.add_argument('--project'); x.add_argument('--title'); x.add_argument('--script'); x.add_argument('--text'); add_common(x); x.add_argument('--render',action='store_true') if name=='build-video' else None
    a=sub.add_parser('approve'); a.add_argument('--project',required=True); a.add_argument('--stage',required=True)
    sub.add_parser('report').add_argument('--project',required=True)
    ns=p.parse_args(); d=ProjectDirectorAgent()
    if ns.cmd=='create-project': path,_=d.create_project(ns.title,script=ns.script,target_duration=ns.duration,automatic=ns.automatic); print(path)
    elif ns.cmd=='approve': print(d.approve(ns.project,ns.stage))
    elif ns.cmd=='report': print((Path(ns.project)/'reports'/'production-report.json').read_text())
    else:
        print(d.build(Path(ns.project) if ns.project else None,title=getattr(ns,'title',None),text=getattr(ns,'text',None),script_path=getattr(ns,'script',None),dry_run=ns.dry_run,render=(ns.cmd=='render' or getattr(ns,'render',False)),skip_approval=ns.skip_approval,max_scenes=ns.max_scenes,no_download=ns.no_download,no_narration=ns.no_narration,no_subtitles=ns.no_subtitles,resume=ns.resume,force=ns.force))
if __name__=='__main__': main()
