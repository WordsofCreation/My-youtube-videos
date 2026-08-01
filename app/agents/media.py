from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import mimetypes, shutil, re
from app.schemas.models import AssetRecord, SceneManifest, AssetCandidate, AssetState, LicenseMetadata
from app.utilities.files import safe_write_json, sha256_file
from app.agents.visual_relevance import VisualRelevanceAgent
class CostControlAgent:
    def __init__(self, paid_budget=0.0): self.paid_budget=paid_budget; self.api_calls={}; self.cost=0.0
    def record(self, provider): self.api_calls[provider]=self.api_calls.get(provider,0)+1
    def require_free(self):
        if self.cost>self.paid_budget: raise RuntimeError('Paid-provider budget exceeded')
def duplicate_key(item): return str(item.get('url') or item.get('link') or item.get('id') or item.get('pageURL'))
def score_asset(item, query='', provider='pexels', used=None, scene_duration=8):
    cand=VisualRelevanceAgent().evaluate(type('S',(),{'primary_subject':query,'action':'','narration':query,'search_queries':[query],'duration':scene_duration,'continuity_group':''})(),item,provider,0,used or set())
    return cand.final_ranking_score if duplicate_key(item) not in (used or set()) else -999
def make_fallback_card(path: Path, text: str, duration: float=8):
    path.parent.mkdir(parents=True,exist_ok=True); svg=path.with_suffix('.svg')
    safe=(text or 'Chef Scott visual placeholder').replace('&','&amp;').replace('<','')[:90]
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"><defs><linearGradient id="g" x1="0" x2="1"><stop stop-color="#3b2416"/><stop offset="1" stop-color="#7a3f20"/></linearGradient></defs><rect width="100%" height="100%" fill="url(#g)"/><text x="960" y="500" font-size="70" font-family="DejaVu Sans, Arial" fill="#fff4df" text-anchor="middle">{safe}</text><text x="960" y="610" font-size="38" font-family="DejaVu Sans, Arial" fill="#ffd89a" text-anchor="middle">Development fallback visual - review required</text></svg>',encoding='utf-8')
    return svg
class VisualAssetAgent:
    def __init__(self, providers, cost, max_candidates=5, download_recommended=False): self.providers=providers; self.cost=cost; self.max_candidates=max_candidates; self.download_recommended=download_recommended; self.seen=set(); self.rankings=[]; self.relevance=VisualRelevanceAgent()
    def _preview(self, project, scene, cand):
        p=project/'visuals'/'previews'/f'scene-{scene.scene_id}-{cand.candidate_id}.svg'; p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="270"><rect width="100%" height="100%" fill="#2f2218"/><text x="24" y="70" fill="#fff4df" font-size="28">Scene {scene.scene_id}</text><text x="24" y="125" fill="#ffd89a" font-size="22">{cand.provider}: {cand.final_ranking_score}/100</text><text x="24" y="180" fill="#fff" font-size="18">metadata preview - human review</text></svg>',encoding='utf-8')
        cand.local_preview_path=str(p); return p
    def acquire(self, project: Path, manifest: SceneManifest, dry_run=False, no_download=False):
        records=[]; all_candidates=[]
        for scene in manifest.scenes:
            candidates=[]
            if not dry_run and not no_download:
                for p in self.providers:
                    for q in scene.search_queries[:3]:
                        try:
                            self.cost.record(p.name); results=p.search_videos(q, limit=self.max_candidates)
                            for i,item in enumerate(results[:self.max_candidates]):
                                cand=self.relevance.evaluate(scene,item,p.name,i,self.seen); self._preview(project,scene,cand); candidates.append(cand)
                        except Exception as e: self.rankings.append({'scene':scene.scene_id,'provider':getattr(p,'name','?'),'error':str(e)})
                    if candidates: break
            if not candidates:
                fake={'id':f'fallback-{scene.scene_id}','width':1920,'height':1080,'duration':scene.duration,'title':' '.join(scene.search_queries)}
                cand=self.relevance.evaluate(scene,fake,'local_fallback',0,self.seen); cand.candidate_id=f'fallback-scene-{scene.scene_id}'; cand.license_metadata=LicenseMetadata(license='Original project-generated fallback card',creator='Chef Scott’s Recipe Table',commercial_use_status='owned'); self._preview(project,scene,cand); candidates=[cand]
            candidates.sort(key=lambda c:c.final_ranking_score, reverse=True); candidates[0].approval_status=AssetState.recommended
            all_candidates.append({'scene_id':scene.scene_id,'recommended_candidate_id':candidates[0].candidate_id,'candidates':[c.model_dump(mode='json') for c in candidates[:self.max_candidates]]})
            selected=None
            selected=None
            if candidates[0].provider not in ['local_fallback'] and not no_download:
                key=candidates[0].source_url or candidates[0].asset_id or candidates[0].candidate_id
                if key not in self.seen:
                    provider=next((p for p in self.providers if p.name==candidates[0].provider),None)
                    if provider:
                        try:
                            self.seen.add(key); selected=provider.download_video({'id':candidates[0].asset_id,'url':candidates[0].source_url}, project/'visuals'/f'scene-{scene.scene_id}.mp4')
                        except Exception as e: self.rankings.append({'scene':scene.scene_id,'download_error':str(e)})
            if selected is None:
                card=make_fallback_card(project/'visuals'/f'scene-{scene.scene_id}.svg', scene.on_screen_text or scene.primary_subject or scene.narration[:60], scene.duration)
                selected=AssetRecord(filename=str(card),source='local_title_card',provider='local',creator='Chef Scott’s Recipe Table',license='Original project-generated asset',license_notes='Generated fallback visual; no external media. Candidate metadata requires human review before replacing.',commercial_use_status='owned',project_usage=f'scene {scene.scene_id}',checksum=sha256_file(card),width=1920,height=1080,duration=scene.duration,download_timestamp=datetime.now(timezone.utc).isoformat())
            scene.asset_path=selected.filename; scene.asset_status='recommended'; scene.selected_asset=selected.model_dump(); records.append(selected)
        safe_write_json(project/'metadata'/'asset-candidates.json',{'max_candidates':self.max_candidates,'downloaded_full_resolution_candidates':False,'scenes':all_candidates}); safe_write_json(project/'metadata'/'assets.json',[r.model_dump() for r in records]); safe_write_json(project/'metadata'/'asset-ranking.json',all_candidates); return manifest,records
class ManualAssetReplacementAgent:
    allowed={'.mp4','.mov','.webm','.jpg','.jpeg','.png','.webp'}; max_bytes=250*1024*1024
    def validate(self,path:Path):
        if path.suffix.lower() not in self.allowed: raise ValueError('unsupported upload type')
        if path.stat().st_size>self.max_bytes: raise ValueError('upload too large')
        head=path.read_bytes()[:256]
        if head.startswith(b'MZ') or b'<script' in head.lower(): raise ValueError('unsafe executable-like file')
        mt=mimetypes.guess_type(path.name)[0] or ''
        if not (mt.startswith('image/') or mt.startswith('video/')): raise ValueError('unsupported MIME type')
        return {'mime_type':mt,'size':path.stat().st_size}
    def replace(self,project:Path,scene_id:int,file:Path,creator='',source='',license='',attribution_requirement='user responsibility',usage_notes=''):
        meta=self.validate(file); destdir=project/'visuals'/'user-provided'; destdir.mkdir(parents=True,exist_ok=True); safe=re.sub(r'[^a-zA-Z0-9_.-]+','-',file.name); dest=destdir/f'scene-{scene_id}-{safe}'; shutil.copy2(file,dest)
        rec=AssetCandidate(candidate_id=f'user-scene-{scene_id}',provider='user_upload',asset_id=dest.name,creator=creator,source_url=source,local_preview_path=str(dest),local_full_resolution_path=str(dest),approval_status=AssetState.replaced,license_metadata=LicenseMetadata(license=license or 'User-provided; operator must verify rights',creator=creator,source_url=source,attribution_requirement=attribution_requirement,commercial_use_status='user responsibility',usage_notes=usage_notes),user_provided=True,original_filename=file.name,reasoning=['User-provided replacement; no visual claims made by automated metadata scorer.'])
        out=project/'metadata'/f'user-replacement-scene-{scene_id}.json'; safe_write_json(out,rec.model_dump(mode='json')|meta); return rec
class LicensingAgent:
    def audit(self, project, assets):
        incomplete=[a.filename for a in assets if not a.license or not a.source]
        data={'approved':not incomplete,'incomplete':incomplete,'assets':[a.model_dump() for a in assets],'summary':{'downloaded_assets':len([a for a in assets if a.provider!='local']),'fallback_visuals':len([a for a in assets if a.provider=='local'])},'phase2_note':'Candidate assets and user uploads require human license verification before publishing.'}
        safe_write_json(project/'reports'/'license-report.json',data); safe_write_json(project/'reports'/'licensing-qc-report.json',{'approved':data['approved'],'blocking':incomplete}); return data
