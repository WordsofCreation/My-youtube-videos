from pathlib import Path
import pytest
from app.schemas.models import SceneManifest, Scene, ScriptPackage, ScriptSection, AssetRecord, StepStatus
from app.agents.narration import NarrationAgent
from app.agents.subtitles import SubtitleAgent
from app.agents.media import VisualAssetAgent, CostControlAgent, LicensingAgent
from app.providers.local import KokoroTTSProvider
from app.rendering.ffmpeg import FFmpegRenderer
from app.pipeline.state import ProjectStateManager
from app.agents.director import ProjectDirectorAgent
from app.utilities.retry import retry

class DummyProvider:
    name='dummy'
    def __init__(self): self.downloads=0
    def search_videos(self, query, orientation='landscape', limit=5): return [{'id':'1','url':'x'}]
    def download_video(self,item,dest):
        self.downloads += 1; dest.write_text('fake')
        return AssetRecord(filename=str(dest),source='dummy',creator='tester',source_url='local',asset_id=item['id'],license='test license',commercial_use_status='allowed')

def script(): return ScriptPackage(title='T', sections=[ScriptSection(name='Hook',narration='one two three four five',estimated_seconds=2)], total_estimated_seconds=2, call_to_action='cta')

def test_scene_manifest_validation():
    with pytest.raises(ValueError): SceneManifest(project_id='p', scenes=[])
    assert SceneManifest(project_id='p', scenes=[Scene(scene_id=1,start_time=0,duration=1,narration='x')]).scenes[0].scene_id==1

def test_script_segmentation(tmp_path):
    segs=NarrationAgent(KokoroTTSProvider()).segment_script(script(), max_words=2)
    assert len(segs)==3

def test_subtitle_generation(tmp_path):
    out=SubtitleAgent().generate(tmp_path, {'segments':[{'start':0,'duration':1.2,'text':'Hello crisp'}]})
    assert Path(out['srt']).read_text().startswith('1')

def test_asset_deduplication_and_provider_fallback(tmp_path):
    m=SceneManifest(project_id='p', scenes=[Scene(scene_id=1,start_time=0,duration=1,narration='x',search_queries=['apple']), Scene(scene_id=2,start_time=1,duration=1,narration='y',search_queries=['apple'])])
    p=DummyProvider(); manifest, records=VisualAssetAgent([p], CostControlAgent()).acquire(tmp_path, m)
    assert p.downloads==1 and len(records)==2
    assert records[1].source=='local_title_card'

def test_api_retry_handling():
    calls={'n':0}
    def flaky():
        calls['n']+=1
        if calls['n']<2: raise RuntimeError('temporary')
        return 'ok'
    assert retry(flaky, attempts=2)=='ok'

def test_ffmpeg_command_construction(tmp_path):
    cmd=FFmpegRenderer().build_landscape_command(tmp_path, 3, tmp_path/'out.mp4')
    assert cmd[0]=='ffmpeg' and 'libx264' in cmd and str(tmp_path/'out.mp4') in cmd

def test_project_resume_behavior(tmp_path):
    m=ProjectStateManager(tmp_path); path,state=m.create('Resume Test'); m.mark(path,state,'x',StepStatus.complete); loaded=m.load(path)
    assert loaded.status['x']==StepStatus.complete

def test_cost_limits():
    c=CostControlAgent(0); c.cost=1
    with pytest.raises(RuntimeError): c.require_free()

def test_license_report_completeness(tmp_path):
    a=AssetRecord(filename='a',source='s',license='l',commercial_use_status='allowed')
    assert LicensingAgent().audit(tmp_path,[a])['approved'] is True

def test_end_to_end_mocked_providers_dry_run(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path=ProjectDirectorAgent().build(title='How to Make Apple Crisp for 50 People', dry_run=True)
    assert (path/'storyboard'/'scene-manifest.json').exists()
    assert (path/'reports'/'production-report.json').exists()
