from pathlib import Path
from datetime import datetime, timezone
import sqlite3
from app.schemas.models import ProjectConfig, ProjectState, StepStatus
from app.utilities.files import slugify, safe_write_json, read_json

PROJECT_SUBDIRS=['source','research','scripts','storyboard','narration','visuals','audio','subtitles','renders','thumbnails','metadata','reports','logs']
class ProjectStateManager:
    def __init__(self, root=Path('projects')):
        self.root=Path(root); self.root.mkdir(exist_ok=True); self.db=self.root/'projects.sqlite3'; self._init_db()
    def _init_db(self):
        with sqlite3.connect(self.db) as c:
            c.execute('create table if not exists projects(project_id text primary key, slug text, title text, path text, updated_at text)')
    def create(self, title, audience='home cooks and food-service cooks', tone='warm educational chef', target_duration=300, automatic=False):
        slug=slugify(title); path=self.root/slug; n=1
        while path.exists() and not (path/'project.json').exists(): n+=1; path=self.root/f'{slug}-{n}'
        path.mkdir(parents=True, exist_ok=True)
        for d in PROJECT_SUBDIRS: (path/d).mkdir(exist_ok=True)
        cfg=ProjectConfig(project_id=slug, title=title, slug=path.name, audience=audience, tone=tone, target_duration=target_duration, automatic=automatic, created_at=datetime.now(timezone.utc).isoformat())
        state=ProjectState(config=cfg, status={})
        self.save(path, state)
        return path, state
    def load(self, project: Path) -> ProjectState:
        return ProjectState.model_validate(read_json(Path(project)/'project.json'))
    def save(self, project: Path, state: ProjectState):
        safe_write_json(Path(project)/'project.json', state.model_dump(mode='json'))
        with sqlite3.connect(self.db) as c:
            c.execute('insert or replace into projects values(?,?,?,?,?)',(state.config.project_id,state.config.slug,state.config.title,str(project),datetime.now(timezone.utc).isoformat()))
    def mark(self, project: Path, state: ProjectState, step: str, status: StepStatus, output: str|None=None):
        state.status[step]=status
        if output: state.outputs[step]=output
        self.save(project,state)
