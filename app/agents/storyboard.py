import re
from app.schemas.models import ScriptPackage, Scene, SceneManifest
VISUALS=['chef slicing apples close up','apple slices mixing with cinnamon sugar','large hotel pan apple dessert preparation','oat brown sugar crisp topping close up','commercial kitchen baking pans oven','golden apple crisp dessert serving spoon']
def sentences(t): return re.findall(r'[^.!?]+[.!?]?', t)
class StoryboardDirectorAgent:
    def create(self, project_id, script: ScriptPackage, min_d=5, max_d=12):
        scenes=[]; t=0.0; sid=1
        for sec in script.sections:
            chunk=''
            for sent in sentences(sec.narration) or [sec.narration]:
                if chunk and len((chunk+' '+sent).split())>32:
                    sid,t=self._add(scenes,sid,t,chunk,sec.name,min_d,max_d)
                    chunk=sent.strip()
                else: chunk=(chunk+' '+sent).strip()
            if chunk: sid,t=self._add(scenes,sid,t,chunk,sec.name,min_d,max_d)
        return SceneManifest(project_id=project_id,scenes=scenes,total_duration_seconds=t)
    def _add(self,scenes,sid,t,text,name,min_d,max_d):
        dur=max(min_d,min(max_d, len(text.split())/145*60)); base=name.lower()
        nouns=' '.join(w for w in re.findall(r'[a-z]+', text.lower()) if w in 'apple apples crisp topping oats butter cinnamon sugar hotel pan pans baking chef slicing dessert service oven'.split())
        qs=[q for q in [f'{nouns} close up'.strip(), f'{base} cooking preparation', VISUALS[(sid-1)%len(VISUALS)]] if len(q)>8][:3]
        scenes.append(Scene(scene_id=sid,sequence=sid,start_time=round(t,3),duration=round(dur,3),estimated_duration_seconds=round(dur,3),narration=text,narration_text=text,search_queries=qs,fallback_queries=['apple crisp preparation','professional kitchen dessert'],onscreen_text=name,on_screen_text=name,priority='high' if sid<=3 else 'normal'))
        return sid+1,t+dur
