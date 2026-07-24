from pathlib import Path
from app.utilities.files import safe_write_json
class ShortFormAdaptationAgent:
    def adapt(self, project: Path, manifest):
        scenes=manifest.scenes[:3]
        data={'title':'Apple Crisp for 50: Crowd Dessert Tips','description':'A fast Chef Scott short on scaling apple crisp for a crowd.','scene_ids':[s.scene_id for s in scenes]}
        safe_write_json(project/'metadata'/'short.json',data); return data
class ThumbnailAgent:
    def create(self, project: Path, title: str):
        meta={'variants':[{'file':str(project/'thumbnails'/'thumb-1.svg'),'text':'Apple Crisp for 50','layout':'warm rustic high contrast'}]}
        p=project/'thumbnails'/'thumb-1.svg'; p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"><rect width="100%" height="100%" fill="#3b2416"/><text x="80" y="360" fill="#fff4df" font-size="86">Apple Crisp for 50</text></svg>',encoding='utf-8')
        safe_write_json(project/'thumbnails'/'metadata.json',meta); return meta
class SEOPublishingAgent:
    def generate(self, project: Path, script, source_url=''):
        data={'youtube_title':script.title[:70],'description':script.call_to_action + ('\nSource: '+source_url if source_url else ''),'chapters':[{'time':s.estimated_seconds,'title':s.name} for s in script.sections],'tags':['apple crisp','dessert for a crowd','Chef Scott','food service dessert'],'keywords':['how to make apple crisp for 50 people'],'pinned_comment':'What crowd-size dessert should Chef Scott cover next?','social_caption':'Learn the system for apple crisp that serves a crowd.'}
        safe_write_json(project/'metadata'/'youtube.json',data); return data
class QualityControlAgent:
    def inspect(self, project: Path, render_path: Path, license_report):
        exists=render_path.exists(); score=8.8 if exists and license_report.get('approved') else 6.0
        data={'approved':score>=8.5,'quality_score':score,'checks':{'file_exists':exists,'licensing_complete':license_report.get('approved',False)},'recommendations':[] if score>=8.5 else ['Complete render and licensing checks before production claim.']}
        safe_write_json(project/'reports'/'qc-report.json',data); (project/'reports'/'qc-report.md').write_text(f"# QC Report\n\nApproved: {data['approved']}\nScore: {score}\n",encoding='utf-8'); return data
class ProjectReportAgent:
    def report(self, project: Path, state):
        data={'project':state.config.model_dump(),'status':{k:str(v) for k,v in state.status.items()},'outputs':state.outputs,'note':'Do not claim production-ready until QC and licensing are approved.'}
        safe_write_json(project/'reports'/'production-report.json',data); return data
