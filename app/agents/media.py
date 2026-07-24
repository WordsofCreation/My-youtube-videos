from pathlib import Path
from app.schemas.models import AssetRecord, SceneManifest
from app.utilities.files import safe_write_json, sha256_file
class CostControlAgent:
    def __init__(self, paid_budget=0.0): self.paid_budget=paid_budget; self.api_calls={}; self.cost=0.0
    def record(self, provider): self.api_calls[provider]=self.api_calls.get(provider,0)+1
    def require_free(self):
        if self.cost>self.paid_budget: raise RuntimeError('Paid-provider budget exceeded')
class VisualAssetAgent:
    def __init__(self, providers, cost): self.providers=providers; self.cost=cost; self.seen=set()
    def acquire(self, project: Path, manifest: SceneManifest, dry_run=False):
        records=[]
        for scene in manifest.scenes:
            if dry_run:
                scene.asset_path=None; continue
            dest=project/'visuals'/f'scene-{scene.scene_id}.mp4'
            selected=None
            for p in self.providers:
                try:
                    self.cost.record(p.name); results=p.search_videos(scene.search_queries[0], limit=3)
                    for item in results:
                        aid=f"{p.name}:{item.get('id')}"
                        if aid not in self.seen:
                            self.seen.add(aid); selected=p.download_video(item,dest); break
                    if selected: break
                except Exception: continue
            if not selected:
                (project/'visuals').mkdir(parents=True, exist_ok=True)
                card=project/'visuals'/f'scene-{scene.scene_id}.txt'; card.write_text(scene.onscreen_text, encoding='utf-8')
                selected=AssetRecord(filename=str(card),source='local_title_card',creator='Chef Scott’s Recipe Table',license='Original project-generated asset',commercial_use_status='owned',project_usage=f'scene {scene.scene_id}',checksum=sha256_file(card))
            scene.asset_path=selected.filename; selected.project_usage=f'scene {scene.scene_id}'; records.append(selected)
        safe_write_json(project/'metadata'/'assets.json',[r.model_dump() for r in records]); return manifest, records
class LicensingAgent:
    def audit(self, project: Path, assets: list[AssetRecord]):
        report=[a.model_dump() for a in assets]
        incomplete=[a.filename for a in assets if not a.license or not a.source]
        data={'approved': not incomplete, 'incomplete': incomplete, 'assets': report}
        safe_write_json(project/'reports'/'license-report.json', data); return data
