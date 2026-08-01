from __future__ import annotations
import re
from pathlib import Path
from app.schemas.models import AssetCandidate, Scene, LicenseMetadata, AssetState

def terms(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", (text or '').lower()) if len(w)>2}

def orientation(width: int|None, height: int|None) -> str:
    if not width or not height: return 'unknown'
    if width==height: return 'square'
    return 'landscape' if width>height else 'portrait'

class VisualRelevanceAgent:
    def evaluate(self, scene: Scene, item: dict, provider: str, rank: int=0, used: set[str]|None=None) -> AssetCandidate:
        used=used or set(); width=item.get('width') or item.get('w') or item.get('video_files',[{}])[0].get('width'); height=item.get('height') or item.get('h') or item.get('video_files',[{}])[0].get('height'); dur=float(item.get('duration') or scene.duration or 0)
        hay=' '.join(str(item.get(k,'')) for k in ['title','tags','url','pageURL','description','alt']).lower()
        want=terms(' '.join([scene.primary_subject, scene.action, scene.narration, ' '.join(scene.search_queries)]))
        got=terms(hay)
        matched=want & got
        relevance=min(60, len(matched)*10 + (15 if scene.primary_subject and any(t in got for t in terms(scene.primary_subject)) else 0) + (10 if scene.action and any(t in got for t in terms(scene.action)) else 0))
        orient=orientation(width,height); technical=0
        technical += 20 if orient=='landscape' else 8 if orient=='portrait' else 0
        technical += 15 if (width or 0) >= 1280 and (height or 0)>=720 else 5
        technical += 15 if dur >= scene.duration else max(0, dur/scene.duration*10) if scene.duration else 0
        dup_key=str(item.get('url') or item.get('pageURL') or item.get('id'))
        penalty=30 if dup_key in used else 0
        continuity=10 if scene.continuity_group and scene.continuity_group in hay else 5
        score=max(0, min(100, relevance+technical+continuity-penalty-rank))
        reasoning=[f"Metadata keywords matched: {', '.join(sorted(matched)[:8]) or 'none'}", f"{orient.title()} orientation inferred from metadata", "Resolution metadata meets preview needs" if (width or 0)>=640 else "Resolution metadata is limited", "Duration metadata covers the scene" if dur>=scene.duration else "Duration metadata is shorter than the scene"]
        concerns=[]
        if penalty: concerns.append('Duplicate or near-duplicate source already used')
        if not matched: concerns.append('Low metadata keyword overlap; requires human visual review')
        if any(t in hay for t in ['logo','watermark','text']): concerns.append('Metadata suggests possible visible text or branding')
        cid=f"{provider}-{item.get('id') or abs(hash(dup_key))%1000000}"
        return AssetCandidate(candidate_id=cid, provider=provider, asset_id=str(item.get('id','')), creator=str(item.get('user',{}).get('name') if isinstance(item.get('user'),dict) else item.get('creator','')), source_url=str(item.get('url') or item.get('pageURL') or ''), width=width, height=height, duration=dur, orientation=orient, relevance_score=round(relevance,2), technical_score=round(technical,2), continuity_score=continuity, duplicate_penalty=penalty, final_ranking_score=round(score,2), license_metadata=LicenseMetadata(license=item.get('license','provider metadata requires verification'), creator=str(item.get('creator','')), source_url=str(item.get('url') or item.get('pageURL') or '')), approval_status=AssetState.pending, reasoning=reasoning, concerns=concerns)
