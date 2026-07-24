from app.schemas.models import ScriptPackage, Scene, SceneManifest
class StoryboardDirectorAgent:
    def create(self, project_id: str, script: ScriptPackage) -> SceneManifest:
        scenes=[]; t=0.0
        for i,s in enumerate(script.sections,1):
            q=[s.name.lower().replace(' technique',''), 'apple crisp cooking close up', 'commercial kitchen dessert preparation']
            scenes.append(Scene(scene_id=i,start_time=t,duration=s.estimated_seconds,narration=s.narration,search_queries=q,onscreen_text=s.name,priority='high' if i in (1,4,5,6,7) else 'normal'))
            t+=s.estimated_seconds
        return SceneManifest(project_id=project_id, scenes=scenes)
