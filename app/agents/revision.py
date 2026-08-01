from __future__ import annotations
from pathlib import Path
from app.utilities.files import read_json, safe_write_json
class RevisionAgent:
    deps={'asset':['render_landscape','render_shorts','qc_landscape','qc_shorts'],'narration':['timing','subtitles','render_landscape','render_shorts','qc_audio','qc_landscape','qc_shorts'],'thumbnail':['thumbnail_outputs','qc_thumbnail'],'brand':['branded_graphics','render_landscape','render_shorts','thumbnail_outputs']}
    def invalidate(self,project:Path,changed:str,scene:int|None=None):
        data={'changed':changed,'scene':scene,'invalidated':self.deps.get(changed,[])}; safe_write_json(project/'metadata'/'invalidation.json',data); return data
    def revise_scene_query(self,project:Path,scene_id:int,new_query:str):
        p=project/'storyboard'/'scene-manifest.json'; data=read_json(p)
        for s in data['scenes']:
            if s['scene_id']==scene_id: s.setdefault('search_queries',[]).insert(0,new_query); s['approval_status']='pending_revision'
        safe_write_json(p,data); return self.invalidate(project,'asset',scene_id)
