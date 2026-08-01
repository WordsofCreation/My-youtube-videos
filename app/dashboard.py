from __future__ import annotations
from pathlib import Path
import html, json
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server
from app.utilities.files import read_json, safe_write_json
from app.agents.media import ManualAssetReplacementAgent
ALLOWED_HOST='127.0.0.1'
def project_status(project:Path):
    def exists(p): return (project/p).exists()
    qc=read_json(project/'reports'/'qc-report.json') if exists('reports/qc-report.json') else {}
    lic=read_json(project/'reports'/'license-report.json') if exists('reports/license-report.json') else {}
    pj=read_json(project/'project.json') if exists('project.json') else {}
    return {'title':pj.get('config',{}).get('title',project.name),'current_pipeline_stage':pj.get('phase',{}).get('current_stage','review'),'script_status':'ready' if exists('scripts/script.json') else 'missing','storyboard_status':'ready' if exists('storyboard/scene-manifest.json') else 'missing','asset_status':'ready' if exists('metadata/asset-candidates.json') else 'missing','narration_status':'ready' if exists('narration/timings.json') else 'missing','render_status':'ready' if exists('renders/landscape.mp4') else 'command-only','qc_score':qc.get('quality_score'),'license_status':'approved' if lic.get('approved') else 'review'}
def app(project:Path):
    def wsgi(environ,start_response):
        path=environ.get('PATH_INFO','/'); method=environ.get('REQUEST_METHOD','GET')
        try:
            if method=='POST':
                size=min(int(environ.get('CONTENT_LENGTH') or 0),1024*1024); body=environ['wsgi.input'].read(size).decode(); form=parse_qs(body)
                if path=='/approve-script': safe_write_json(project/'approvals'/'script-review.json',{'approved':True,'notes':form.get('notes',[''])[0]}); status='303 See Other'; headers=[('Location','/script')]; start_response(status,headers); return [b'']
                if path=='/approve-asset': safe_write_json(project/'approvals'/f"asset-scene-{form.get('scene',[''])[0]}.json",{'candidate_id':form.get('candidate',[''])[0],'approved':True}); status='303 See Other'; start_response(status,[('Location','/assets')]); return [b'']
            if path=='/': body=render_project(project)
            elif path=='/script': body=render_script(project)
            elif path=='/storyboard': body=render_storyboard(project)
            elif path=='/assets': body=render_assets(project)
            elif path=='/render': body=render_render(project)
            else: start_response('404 Not Found',[('Content-Type','text/plain')]); return [b'not found']
            start_response('200 OK',[('Content-Type','text/html; charset=utf-8'),('X-Content-Type-Options','nosniff')]); return [body.encode()]
        except Exception as e:
            start_response('500 Internal Server Error',[('Content-Type','text/plain')]); return [str(e).encode()]
    return wsgi
def nav(): return '<nav><a href="/">Project</a> <a href="/script">Script</a> <a href="/storyboard">Storyboard</a> <a href="/assets">Assets</a> <a href="/render">Render</a></nav>'
def page(title,body): return f'<!doctype html><meta charset="utf-8"><title>{html.escape(title)}</title><style>body{{font-family:system-ui;margin:2rem;max-width:1100px}}textarea{{width:100%;height:20rem}}.card{{border:1px solid #ddd;padding:1rem;margin:1rem 0}}img,video{{max-width:220px}}</style>{nav()}<h1>{html.escape(title)}</h1>{body}'
def render_project(project):
    st=project_status(project); rows=''.join(f'<tr><th>{html.escape(k)}</th><td>{html.escape(str(v))}</td></tr>' for k,v in st.items())
    return page('Project Review',f'<table>{rows}</table><p>Dashboard binds to localhost by default and never displays environment variables or API keys.</p>')
def render_script(project):
    data=read_json(project/'scripts'/'script.json'); text='\n\n'.join(s.get('narration','') for s in data.get('sections',[])); return page('Script Review',f'<form method="post" action="/approve-script"><textarea name="script">{html.escape(text)}</textarea><p>Estimated runtime: {data.get("total_estimated_seconds")} seconds</p><button>Approve script</button></form>')
def render_storyboard(project):
    data=read_json(project/'storyboard'/'scene-manifest.json'); cards=''.join(f"<div class=card><h3>Scene {s['scene_id']}: {html.escape(str(s.get('purpose')))}</h3><p>{html.escape(s.get('narration',''))}</p><p>Queries: {html.escape(', '.join(s.get('search_queries',[])))}</p><p>Focal point: {s.get('focal_point')}</p></div>" for s in data.get('scenes',[])); return page('Storyboard Review',cards)
def render_assets(project):
    data=read_json(project/'metadata'/'asset-candidates.json'); out=''
    for sc in data.get('scenes',[]):
        out+=f"<h2>Scene {sc['scene_id']}</h2>"
        for c in sc.get('candidates',[]): out+=f"<div class=card><p>{html.escape(c['candidate_id'])} score {c.get('final_ranking_score')}</p><p>{html.escape('; '.join(c.get('reasoning',[])))}</p><form method=post action=/approve-asset><input name=scene value='{sc['scene_id']}' hidden><input name=candidate value='{html.escape(c['candidate_id'])}' hidden><button>Approve</button></form></div>"
    return page('Asset Review',out)
def render_render(project):
    qc=read_json(project/'reports'/'qc-report.json') if (project/'reports'/'qc-report.json').exists() else {}; return page('Render Review',f'<p>Landscape render: {html.escape(str(project/"renders"/"landscape.mp4"))}</p><pre>{html.escape(json.dumps(qc,indent=2))}</pre>')
def serve(project:Path,host='127.0.0.1',port=8765):
    with make_server(host,port,app(project)) as httpd:
        print(f'Local dashboard: http://{host}:{port}')
        httpd.serve_forever()
