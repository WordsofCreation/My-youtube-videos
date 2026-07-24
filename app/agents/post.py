import json, subprocess, shutil
from pathlib import Path
from app.utilities.files import safe_write_json
class ShortFormAdaptationAgent:
    def adapt(self,project,manifest): data={'title':'Apple Crisp for 50: Crowd Dessert Tips','scene_ids':[s.scene_id for s in manifest.scenes[:3]]}; safe_write_json(project/'metadata'/'short.json',data); return data
class ThumbnailAgent:
    def create(self,project,title):
        p=project/'thumbnails'/'thumb-1.svg'; p.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"><rect width="100%" height="100%" fill="#3b2416"/><text x="80" y="360" fill="#fff4df" font-size="86">Apple Crisp for 50</text></svg>',encoding='utf-8'); data={'variants':[{'file':str(p),'text':'Apple Crisp for 50'}]}; safe_write_json(project/'thumbnails'/'metadata.json',data); return data
class SEOPublishingAgent:
    def generate(self,project,script,source_url=''): data={'youtube_title':script.title[:70],'description':script.call_to_action,'tags':['apple crisp','dessert for a crowd'],'chapters':[{'title':s.name,'duration':s.estimated_seconds} for s in script.sections]}; safe_write_json(project/'metadata'/'youtube.json',data); return data
class QualityControlAgent:
    def inspect(self,project,render_path,license_report,narration=None,manifest=None,subtitles=None):
        checks={}; rec=[]; score=100
        checks['file_exists']=Path(render_path).exists(); checks['not_empty']=checks['file_exists'] and Path(render_path).stat().st_size>0
        if not checks['file_exists']: score-=35; rec.append('Install FFmpeg and run render to create the MP4.')
        checks['licensing_complete']=license_report.get('approved',False); checks['subtitle_file_exists']=bool(subtitles and Path(subtitles).exists())
        checks['no_missing_scene_assets']=not manifest or all(s.asset_path for s in manifest.scenes)
        for k in ['licensing_complete','subtitle_file_exists','no_missing_scene_assets']:
            if not checks[k]: score-=10
        checks.update({'video_stream':False,'audio_stream':False,'resolution_correct':False,'pixel_format_web':False,'codec_supported':False,'duration_matches_narration':False})
        if checks['file_exists'] and shutil.which('ffprobe'):
            try:
                out=subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(render_path)],text=True); meta=json.loads(out); streams=meta.get('streams',[]); v=next((s for s in streams if s.get('codec_type')=='video'),{}); a=next((s for s in streams if s.get('codec_type')=='audio'),{})
                checks['video_stream']=bool(v); checks['audio_stream']=bool(a); checks['resolution_correct']=v.get('width')==1920 and v.get('height')==1080; checks['pixel_format_web']=v.get('pix_fmt')=='yuv420p'; checks['codec_supported']=v.get('codec_name')=='h264' and a.get('codec_name')=='aac'; dur=float(meta.get('format',{}).get('duration',0)); ndur=(narration or {}).get('duration',dur); checks['duration_matches_narration']=abs(dur-ndur)<3
            except Exception as e: rec.append(f'ffprobe failed: {e}'); score-=15
        elif not shutil.which('ffprobe'): rec.append('FFprobe is not installed; stream checks could not run.'); score-=10
        approved=score>=80 and checks['file_exists']
        data={'approved':approved,'quality_score':max(0,score),'checks':checks,'recommendations':rec,'blocks_final_approval':not approved}
        safe_write_json(project/'reports'/'qc-report.json',data); (project/'reports'/'qc-report.md').write_text('# QC Report\n\nScore: %s/100\n\nApproved: %s\n\n%s\n'%(data['quality_score'],approved,'\n'.join('- '+r for r in rec)),encoding='utf-8'); return data
class ProjectReportAgent:
    def report(self,project,state,script=None,narration=None,manifest=None,assets=None,qc=None,license_report=None):
        data={'project_title':state.config.title,'source_input':state.phase.source_path if state.phase else '', 'script_word_count':len((script.narration if script else '').split()),'narration_duration':(narration or {}).get('duration',0),'number_of_scenes':len(manifest.scenes) if manifest else 0,'media_providers_used':sorted({a.provider or a.source for a in (assets or [])}),'downloaded_assets':len([a for a in (assets or []) if a.provider!='local']),'fallback_visuals':len([a for a in (assets or []) if a.provider=='local']),'render_settings':{'resolution':'1920x1080','codec':'H.264/AAC','fps':30},'output_paths':state.outputs,'qc_score':(qc or {}).get('quality_score'),'licensing_summary':(license_report or {}).get('summary',{}),'api_usage':{},'estimated_cost':0,'known_limitations':['Development TTS fallback is not final production narration when Kokoro is unavailable.'],'recommended_improvements':['Use live stock credentials for richer visuals.']}
        safe_write_json(project/'reports'/'production-report.json',data); (project/'reports'/'production-report.md').write_text('# Production Report\n\n'+json.dumps(data,indent=2),encoding='utf-8'); return data
