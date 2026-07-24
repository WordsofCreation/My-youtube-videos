import argparse
from pathlib import Path
from app.agents.director import ProjectDirectorAgent

def main():
    p=argparse.ArgumentParser(prog='python -m app')
    sub=p.add_subparsers(dest='cmd', required=True)
    c=sub.add_parser('create-project'); c.add_argument('--title', required=True); c.add_argument('--duration', type=int, default=300); c.add_argument('--automatic', action='store_true')
    b=sub.add_parser('build-video'); b.add_argument('--project'); b.add_argument('--title'); b.add_argument('--text'); b.add_argument('--url'); b.add_argument('--dry-run', action='store_true'); b.add_argument('--render', action='store_true')
    r=sub.add_parser('render'); r.add_argument('--project', required=True)
    q=sub.add_parser('qc'); q.add_argument('--project', required=True)
    s=sub.add_parser('build-short'); s.add_argument('--project', required=True)
    g=sub.add_parser('regenerate-scene'); g.add_argument('--project', required=True); g.add_argument('--scene', type=int, required=True)
    rep=sub.add_parser('report'); rep.add_argument('--project', required=True)
    a=p.parse_args(); d=ProjectDirectorAgent()
    if a.cmd=='create-project': path,_=d.create_project(a.title,target_duration=a.duration,automatic=a.automatic); print(path)
    elif a.cmd=='build-video': print(d.build(Path(a.project) if a.project else None, title=a.title, text=a.text, url=a.url, dry_run=a.dry_run, render=a.render))
    elif a.cmd=='render': print(d.build(Path(a.project), dry_run=False, render=True))
    elif a.cmd=='qc': print(Path(a.project)/'reports'/'qc-report.json')
    elif a.cmd=='build-short': print(Path(a.project)/'metadata'/'short.json')
    elif a.cmd=='regenerate-scene': print(f'Regenerate scene {a.scene}: rerun build-video in dry-run or replace asset manually in visuals/.')
    elif a.cmd=='report': print((Path(a.project)/'reports'/'production-report.json').read_text())
if __name__=='__main__': main()
