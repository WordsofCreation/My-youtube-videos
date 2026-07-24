from pathlib import Path
from datetime import datetime, timezone
from app.schemas.models import AssetRecord, SceneManifest
from app.utilities.files import safe_write_json, sha256_file
class CostControlAgent:
    def __init__(self, paid_budget=0.0): self.paid_budget=paid_budget; self.api_calls={}; self.cost=0.0
    def record(self, provider): self.api_calls[provider]=self.api_calls.get(provider,0)+1
    def require_free(self):
        if self.cost>self.paid_budget: raise RuntimeError('Paid-provider budget exceeded')
def duplicate_key(item): return str(item.get('url') or item.get('link') or item.get('id') or item.get('pageURL'))
def score_asset(item, query='', provider='pexels', used=None, scene_duration=8):
    used=used or set(); w=item.get('width') or item.get('video_files',[{}])[0].get('width') or 0; h=item.get('height') or item.get('video_files',[{}])[0].get('height') or 0; dur=item.get('duration') or 10
    if duplicate_key(item) in used: return -999
    score=0
    score += 30 if w>=h else -40; score += min(25,(w*h)/(1920*1080)*25); score += 15 if dur>=scene_duration else -25; score += 10 if provider=='pexels' else 7; score += 10 if item.get('url') or item.get('pageURL') else -50
    return round(score,2)
def make_fallback_card(path: Path, text: str, duration: float=8):
    path.parent.mkdir(parents=True,exist_ok=True)
    # SVG is deterministic, readable, and can be rendered by FFmpeg when installed.
    svg=path.with_suffix('.svg')
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"><defs><linearGradient id="g" x1="0" x2="1"><stop stop-color="#3b2416"/><stop offset="1" stop-color="#7a3f20"/></linearGradient></defs><rect width="100%" height="100%" fill="url(#g)"/><text x="960" y="510" font-size="74" font-family="DejaVu Sans" fill="#fff4df" text-anchor="middle">{text[:80]}</text><text x="960" y="610" font-size="42" font-family="DejaVu Sans" fill="#ffd89a" text-anchor="middle">Chef Scott’s Recipe Table</text></svg>',encoding='utf-8')
    return svg
class VisualAssetAgent:
    def __init__(self, providers, cost): self.providers=providers; self.cost=cost; self.seen=set(); self.rankings=[]
    def acquire(self, project: Path, manifest: SceneManifest, dry_run=False, no_download=False):
        records=[]
        for scene in manifest.scenes:
            selected=None; candidates=[]
            if not dry_run and not no_download:
                for p in self.providers:
                    for q in scene.search_queries[:3]:
                        try:
                            self.cost.record(p.name); results=p.search_videos(q, limit=5)
                            for item in results: candidates.append((score_asset(item,q,p.name,self.seen,scene.duration),p,item,q))
                        except Exception as e: self.rankings.append({'scene':scene.scene_id,'provider':getattr(p,'name','?'),'error':str(e)})
                    if candidates: break
                candidates.sort(key=lambda x:x[0], reverse=True)
                for score,p,item,q in candidates:
                    if score<0: continue
                    key=duplicate_key(item)
                    if key in self.seen: continue
                    try:
                        self.seen.add(key); dest=project/'visuals'/f'scene-{scene.scene_id}.mp4'; selected=p.download_video(item,dest); self.rankings.append({'scene':scene.scene_id,'query':q,'score':score,'asset_id':selected.asset_id,'provider':p.name}); break
                    except Exception as e: self.rankings.append({'scene':scene.scene_id,'download_error':str(e)})
            if not selected:
                card=make_fallback_card(project/'visuals'/f'scene-{scene.scene_id}.svg', scene.onscreen_text or scene.narration[:60], scene.duration)
                selected=AssetRecord(filename=str(card),source='local_title_card',provider='local',creator='Chef Scott’s Recipe Table',license='Original project-generated asset',license_notes='Generated fallback visual; no external media.',commercial_use_status='owned',project_usage=f'scene {scene.scene_id}',checksum=sha256_file(card),width=1920,height=1080,duration=scene.duration,download_timestamp=datetime.now(timezone.utc).isoformat())
            scene.asset_path=selected.filename; scene.asset_status='selected'; scene.selected_asset=selected.model_dump(); records.append(selected)
        safe_write_json(project/'metadata'/'assets.json',[r.model_dump() for r in records]); safe_write_json(project/'metadata'/'asset-ranking.json',self.rankings); return manifest,records
class LicensingAgent:
    def audit(self, project, assets):
        incomplete=[a.filename for a in assets if not a.license or not a.source]
        data={'approved':not incomplete,'incomplete':incomplete,'assets':[a.model_dump() for a in assets],'summary':{'downloaded_assets':len([a for a in assets if a.provider!='local']),'fallback_visuals':len([a for a in assets if a.provider=='local'])}}
        safe_write_json(project/'reports'/'license-report.json',data); return data
