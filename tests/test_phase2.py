from pathlib import Path
import pytest
from app.schemas.models import Scene, SceneManifest, ScriptPackage, ScriptSection, ScenePurpose, AssetState
from app.agents.storyboard import StoryboardDirectorAgent
from app.agents.visual_relevance import VisualRelevanceAgent
from app.agents.media import VisualAssetAgent, CostControlAgent, ManualAssetReplacementAgent
from app.agents.brand import BrandTemplateAgent
from app.rendering.ffmpeg import FFmpegRenderer
from app.agents.audio_quality import BackgroundMusicAgent, AudioQualityAgent
from app.agents.post import ShortFormAdaptationAgent, ThumbnailAgent, QualityControlAgent
from app.agents.revision import RevisionAgent
from app.agents.vertical import crop_filter
from app.agents.subtitles import SubtitleAgent
from app.dashboard import project_status, app as dashboard_app

def pkg(): return ScriptPackage(title='Apple Crisp',sections=[ScriptSection(name='Hook',narration='Stop scaling apple crisp like a home pan.',estimated_seconds=6),ScriptSection(name='Ingredients',narration='Mix sliced apples with cinnamon sugar in a hotel pan. Spread oat crumble topping and bake until golden. Avoid soggy filling by keeping topping loose.',estimated_seconds=30),ScriptSection(name='CTA',narration='Subscribe for more chef tips.',estimated_seconds=5)],total_estimated_seconds=41,call_to_action='Subscribe')
def manifest(): return StoryboardDirectorAgent().create('p',pkg())
def test_scene_purpose_classification_and_visual_diversity():
    m=manifest(); assert m.scenes[0].purpose==ScenePurpose.hook; assert m.visual_diversity_score>0; assert all(s.camera_angle for s in m.scenes)
def test_candidate_ranking_metadata_explanations():
    s=manifest().scenes[1]; c=VisualRelevanceAgent().evaluate(s,{'id':'1','title':'sliced apples mixing cinnamon sugar close up','width':1920,'height':1080,'duration':12,'url':'https://example.test/1'},'fixture')
    assert c.final_ranking_score>50 and c.reasoning and c.approval_status==AssetState.pending
def test_candidate_preview_generation(tmp_path):
    m=manifest(); va=VisualAssetAgent([],CostControlAgent(),max_candidates=5); va.acquire(tmp_path,m,dry_run=True)
    assert (tmp_path/'metadata'/'asset-candidates.json').exists(); assert list((tmp_path/'visuals'/'previews').glob('*.svg'))
def test_manual_asset_replacement_and_upload_validation(tmp_path):
    f=tmp_path/'upload.jpg'; f.write_bytes(b'\xff\xd8\xff\xe0fakejpg')
    rec=ManualAssetReplacementAgent().replace(tmp_path,2,f,creator='me',license='user provided')
    assert rec.user_provided and Path(rec.local_full_resolution_path).exists()
    bad=tmp_path/'bad.jpg'; bad.write_bytes(b'MZ executable')
    with pytest.raises(ValueError): ManualAssetReplacementAgent().validate(bad)
def test_dashboard_status_and_routes(tmp_path):
    (tmp_path/'scripts').mkdir(); (tmp_path/'scripts'/'script.json').write_text('{"sections":[]}')
    (tmp_path/'storyboard').mkdir(); (tmp_path/'storyboard'/'scene-manifest.json').write_text('{"scenes":[]}')
    assert project_status(tmp_path)['script_status']=='ready'
    environ={'PATH_INFO':'/','REQUEST_METHOD':'GET'}; seen={}
    body=b''.join(dashboard_app(tmp_path)(environ,lambda st,h: seen.setdefault('status',st)))
    assert seen['status'].startswith('200') and b'Project Review' in body
def test_approval_revision_invalidation(tmp_path):
    (tmp_path/'storyboard').mkdir(); (tmp_path/'storyboard'/'scene-manifest.json').write_text('{"project_id":"p","scenes":[{"scene_id":7,"duration":5,"narration":"x"}]}')
    inv=RevisionAgent().revise_scene_query(tmp_path,7,'chef spreading oat crumble over sliced apples')
    assert 'render_landscape' in inv['invalidated']
def test_brand_template_loading(): assert BrandTemplateAgent().load('rustic-culinary')['brand_name'].startswith('Chef Scott')
def test_lower_third_and_transition_duration():
    r=FFmpegRenderer(); assert 'drawtext' in r.lower_third_filter('Chef tip'); assert r.transition_adjusted_duration([10,10,10])==29.3
def test_music_ducking_command_construction(tmp_path):
    cmd=BackgroundMusicAgent().build_mix_command(tmp_path/'n.wav',tmp_path/'m.wav',tmp_path/'out.m4a',30)
    assert 'amix' in ' '.join(cmd) and 'loudnorm' in ' '.join(cmd)
def test_audio_qc_missing_audio(tmp_path): assert AudioQualityAgent().inspect(tmp_path,'',0)['findings'][0]['severity']=='blocking'
def test_short_form_script_extraction(tmp_path):
    data=ShortFormAdaptationAgent().adapt(tmp_path,manifest()); assert len(data['candidates'])==2 and (tmp_path/'shorts'/'short-candidate-1.json').exists()
def test_vertical_crop_strategies_and_focal_point(): assert '0.3' in crop_filter('manual_focal_point',focal_point={'x':0.3,'y':0.4})
def test_thumbnail_generation(tmp_path): assert len(ThumbnailAgent().create(tmp_path,'Apple')['variants'])==3
def test_subtitle_presets(tmp_path):
    out=SubtitleAgent().generate(tmp_path,{'segments':[{'start':0,'duration':1,'text':'Mix sliced apples with cinnamon sugar.'}]},preset='vertical',filename='vertical-captions')
    assert Path(out['json']).read_text().find('lower-middle')>0
def test_multi_output_qc_scoring(tmp_path):
    m=manifest(); q=QualityControlAgent().inspect(tmp_path,tmp_path/'missing.mp4',{'approved':True},{'duration':1},m,None,'short-1')
    assert q['report_type']=='short-1' and 'technical_integrity' in q['categories']
def test_scene_specific_rerender_behavior(tmp_path): assert 'render_landscape' in RevisionAgent().invalidate(tmp_path,'asset',7)['invalidated']
