from pathlib import Path
from datetime import datetime, timezone
import sqlite3
from app.schemas.models import ProjectConfig, ProjectState, ProjectPhaseState, StepStatus
from app.utilities.files import slugify, safe_write_json, read_json
PROJECT_SUBDIRS=['source','research','scripts','storyboard','narration','visuals','audio','subtitles','renders','thumbnails','metadata','reports','logs','approvals','cache']
def now(): return datetime.now(timezone.utc).isoformat()
class ProjectStateManager:
    def __init__(self, root=Path('projects')):
        self.root=Path(root); self.root.mkdir(exist_ok=True); self.db=self.root/'projects.sqlite3'; self._init_db()
    def _init_db(self):
        with sqlite3.connect(self.db) as c: c.execute('create table if not exists projects(project_id text primary key, slug text, title text, path text, updated_at text)')
    def create(self,title,audience='home cooks and food-service cooks',tone='warm educational chef',target_duration=300,automatic=False,source_type='',source_path='',force=False):
        slug=slugify(title); path=self.root/slug
        if path.exists() and (path/'project.json').exists() and not force: return path,self.load(path)
        path.mkdir(parents=True,exist_ok=True); [(path/d).mkdir(exist_ok=True) for d in PROJECT_SUBDIRS]
        cfg=ProjectConfig(project_id=slug,title=title,slug=path.name,audience=audience,tone=tone,target_duration=target_duration,automatic=automatic,created_at=now())
        phase=ProjectPhaseState(project_id=slug,slug=path.name,title=title,created_at=cfg.created_at,updated_at=cfg.created_at,source_type=source_type,source_path=source_path,target_duration_seconds=target_duration)
        state=ProjectState(config=cfg,phase=phase); self.save(path,state); return path,state
    def load(self, project: Path):
        data=read_json(Path(project)/'project.json')
        if isinstance(data.get('config'),dict): data['config']=ProjectConfig(**data['config'])
        if isinstance(data.get('phase'),dict): data['phase']=ProjectPhaseState(**data['phase'])
        return ProjectState.model_validate(data)
    def save(self,project,state):
        if state.phase: state.phase.updated_at=now()
        safe_write_json(Path(project)/'project.json', state.model_dump(mode='json'))
        with sqlite3.connect(self.db) as c: c.execute('insert or replace into projects values(?,?,?,?,?)',(state.config.project_id,state.config.slug,state.config.title,str(project),now()))
    def mark(self,project,state,step,status,output=None,error=None):
        state.status[step]=status
        if output: state.outputs[step]=str(output)
        if state.phase:
            state.phase.current_stage=step; state.phase.stage_timestamps[step]=now()
            if status in (StepStatus.complete,StepStatus.approved) and step not in state.phase.completed_stages: state.phase.completed_stages.append(step)
            if status==StepStatus.failed: state.phase.failed_stages.append({'stage':step,'error':str(error or '')}); state.phase.errors.append({'stage':step,'error':str(error or ''),'timestamp':now()})
        self.save(project,state)
