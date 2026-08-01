import re
from app.schemas.models import ScriptPackage, Scene, SceneManifest, ScenePurpose
PERSPECTIVES=['wide','medium','close-up']
NEG=['cartoon','raw meat','restaurant sign','watermark','logo']
def sentences(t): return re.findall(r'[^.!?]+[.!?]?', t)
def classify(name,text,sid,total_hint=0):
    s=(name+' '+text).lower()
    if sid==1 or 'hook' in s: return ScenePurpose.hook
    if 'ingredient' in s or any(w in s for w in ['apples','oats','sugar','butter','cinnamon']): return ScenePurpose.ingredient_overview if sid<4 else ScenePurpose.process_demonstration
    if any(w in s for w in ['warning','safe','cool','reheat','temperature']): return ScenePurpose.warning
    if any(w in s for w in ['mistake','avoid','too wet','soggy']): return ScenePurpose.common_mistake
    if any(w in s for w in ['tip','chef']): return ScenePurpose.chef_tip
    if any(w in s for w in ['pan','oven','sheet','hotel pan']): return ScenePurpose.equipment_detail
    if any(w in s for w in ['serve','summary','recap']): return ScenePurpose.summary
    if any(w in s for w in ['subscribe','comment','call to action']): return ScenePurpose.call_to_action
    if any(w in s for w in ['mix','slice','spread','bake','stir','melt']): return ScenePurpose.process_demonstration
    return ScenePurpose.technique_explanation

def diversity(scenes):
    if len(scenes)<2: return 100
    score=100
    for a,b in zip(scenes,scenes[1:]):
        if a.primary_subject==b.primary_subject: score-=8
        if a.camera_angle==b.camera_angle: score-=5
        if a.purpose==b.purpose: score-=3
    score += min(10, len({s.continuity_group for s in scenes if s.continuity_group}))
    return max(0,min(100,round(score,2)))

class StoryboardDirectorAgent:
    def create(self, project_id, script: ScriptPackage, min_d=5, max_d=12):
        scenes=[]; t=0.0; sid=1
        for sec in script.sections:
            chunk=''
            for sent in sentences(sec.narration) or [sec.narration]:
                if chunk and len((chunk+' '+sent).split())>34:
                    sid,t=self._add(scenes,sid,t,chunk,sec.name,min_d,max_d)
                    chunk=sent.strip()
                else: chunk=(chunk+' '+sent).strip()
            if chunk: sid,t=self._add(scenes,sid,t,chunk,sec.name,min_d,max_d)
        manifest=SceneManifest(project_id=project_id,scenes=scenes,total_duration_seconds=t)
        manifest.visual_diversity_score=diversity(scenes)
        if manifest.visual_diversity_score<85: manifest.planning_notes.append('Some adjacent scenes share subject, purpose, or camera angle; review asset choices for variety.')
        return manifest
    def _subject_action(self,text):
        l=text.lower(); subject='apple crisp'
        for cand in ['sliced apples','oat crumble topping','hotel pan','melted butter','cinnamon sugar','commercial oven','finished apple crisp']:
            if any(w in l for w in cand.split()): subject=cand; break
        action='preparing'
        for cand in ['slicing','mixing','spreading','baking','serving','cooling','measuring']:
            if cand.rstrip('ing') in l or cand in l: action=cand; break
        return subject,action
    def _add(self,scenes,sid,t,text,name,min_d,max_d):
        dur=max(min_d,min(max_d, len(text.split())/145*60)); purpose=classify(name,text,sid)
        subject,action=self._subject_action(text); angle=PERSPECTIVES[(sid-1)%3]
        group='intro' if sid<=2 else 'apple-filling' if 'apple' in subject else 'topping' if 'topping' in subject or 'oat' in subject else 'baking-service'
        query=f"{subject} {action} cooking {angle}"
        broader=f"{subject} cooking preparation"
        risks=[]; user=False
        if '50' in text or 'hotel pan' in text.lower(): risks.append('Stock media may not show true food-service scale; user footage recommended for accuracy.'); user=True
        scenes.append(Scene(scene_id=sid,sequence=sid,start_time=round(t,3),duration=round(dur,3),estimated_duration_seconds=round(dur,3),purpose=purpose,narration=text,narration_text=text,visual_strategy='stock_video',primary_subject=subject,action=action,camera_angle=angle,search_queries=[query,broader,f"professional kitchen {subject}"],fallback_queries=['apple crisp preparation','professional kitchen dessert'],negative_terms=NEG,onscreen_text=name if purpose in [ScenePurpose.hook,ScenePurpose.summary,ScenePurpose.call_to_action] else '',on_screen_text=name if purpose in [ScenePurpose.hook,ScenePurpose.summary,ScenePurpose.call_to_action] else '',overlay_type='chef_tip' if purpose==ScenePurpose.chef_tip else 'warning' if purpose==ScenePurpose.warning else 'lower_third',transition_in='crossfade' if sid>1 else 'fade',transition_out='cut' if purpose==ScenePurpose.process_demonstration else 'crossfade',motion_style='natural',continuity_group=group,priority='high' if purpose in [ScenePurpose.hook,ScenePurpose.warning,ScenePurpose.process_demonstration] else 'normal',stock_risk_notes=risks,user_footage_recommended=user,portrait_strategy='animated_crop' if angle=='wide' else 'center_crop'))
        return sid+1,t+dur
