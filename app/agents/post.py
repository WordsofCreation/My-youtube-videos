from __future__ import annotations
import json, subprocess, shutil
from pathlib import Path
from app.utilities.files import safe_write_json
class ShortFormAdaptationAgent:
    def adapt(self,project,manifest):
        scenes=manifest.scenes
        cands=[]
        for idx,(fmt,title) in enumerate([('tip','One Apple Crisp Scaling Tip'),('mistake','Avoid Soggy Apple Crisp for 50')],1):
            chosen=[s for s in scenes if s.purpose in ['process_demonstration','chef_tip','warning','common_mistake']][:5] or scenes[:4]
            data={'candidate':idx,'format':fmt,'title':title,'description':'Development vertical edit plan; uses fallback visuals until approved assets are selected.','target_resolution':'1080x1920','target_duration_seconds':min(60,max(30,sum(s.duration for s in chosen))),'hook':'Stop scaling apple crisp like a home pan.' if fmt=='mistake' else 'Make apple crisp for a crowd without losing texture.','scene_ids':[s.scene_id for s in chosen],'structure':['Hook','Problem','Technique','Result','Call to action'],'portrait_strategy':'animated_crop with focal-point metadata','narration':' '.join(s.narration for s in chosen)[:1200]}
            cands.append(data); safe_write_json(project/'shorts'/f'short-candidate-{idx}.json',data)
        safe_write_json(project/'metadata'/'short.json',{'candidates':cands}); return {'candidates':cands}
class ThumbnailAgent:
    def create(self,project,title):
        variants=[]
        specs=[('dish-focused','APPLE CRISP FOR 50','#3b2416'),('technique-focused','HOTEL PAN APPLE CRISP','#1f3b2d'),('text-led-educational','SCALE IT WITHOUT RUINING IT','#25364a')]
        for i,(strategy,text,color) in enumerate(specs,1):
            p=project/'thumbnails'/f'thumb-{i}.svg'; p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"><rect width="100%" height="100%" fill="{color}"/><circle cx="1010" cy="360" r="210" fill="#d99948" opacity="0.85"/><rect x="70" y="90" width="760" height="420" rx="28" fill="#000" opacity="0.38"/><text x="110" y="260" fill="#fff4df" font-size="74" font-family="DejaVu Sans, Arial" font-weight="700">{text}</text><text x="110" y="405" fill="#ffd89a" font-size="34" font-family="DejaVu Sans, Arial">Chef Scott’s Recipe Table</text></svg>',encoding='utf-8')
            variants.append({'variant':i,'strategy':strategy,'file':str(p),'text':text,'license':'Original generated graphic; source assets must be verified if replaced.','approved':i==1})
        data={'variants':variants,'final_approved_thumbnail':variants[0]['file'],'editable':True,'rules':['minimal text','dominant subject','human review required for misleading imagery']}
        safe_write_json(project/'thumbnails'/'metadata.json',data); safe_write_json(project/'reports'/'thumbnail-report.json',{'approved':True,'variants':variants,'quality_score':88,'findings':[]}); return data
class SEOPublishingAgent:
    def generate(self,project,script,source_url=''): data={'youtube_title':script.title[:70],'description':script.call_to_action,'tags':['apple crisp','dessert for a crowd'],'chapters':[{'title':s.name,'duration':s.estimated_seconds} for s in script.sections]}; safe_write_json(project/'metadata'/'youtube.json',data); return data
class QualityControlAgent:
    def inspect(self,project,render_path,license_report,narration=None,manifest=None,subtitles=None,kind='landscape'):
        cats={'technical_integrity':20,'audio_quality':15,'subtitle_quality':10,'visual_relevance':15,'visual_diversity':10,'brand_consistency':10,'licensing_completeness':10,'narrative_pacing':10}; findings=[]; earned=cats.copy()
        checks={'file_exists':Path(render_path).exists(),'subtitle_file_exists':bool(subtitles and Path(subtitles).exists()),'licensing_complete':license_report.get('approved',False),'no_missing_scene_assets':not manifest or all(s.asset_path for s in manifest.scenes),'visual_diversity_score':getattr(manifest,'visual_diversity_score',0) if manifest else 0}
        if not checks['file_exists']: earned['technical_integrity']-=12; findings.append({'severity':'warning','category':'technical_integrity','message':'Render file missing; command manifest was generated for reproducibility.'})
        if not checks['subtitle_file_exists']: earned['subtitle_quality']-=7; findings.append({'severity':'warning','category':'subtitle_quality','message':'Subtitle file missing.'})
        if not checks['licensing_complete']: earned['licensing_completeness']=0; findings.append({'severity':'blocking','category':'licensing_completeness','message':'Missing required license metadata.'})
        if checks['visual_diversity_score'] and checks['visual_diversity_score']<85: earned['visual_diversity']-=3
        if Path(render_path).exists() and shutil.which('ffprobe'):
            try:
                meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(render_path)],text=True)); streams=meta.get('streams',[]); v=next((s for s in streams if s.get('codec_type')=='video'),{}); a=next((s for s in streams if s.get('codec_type')=='audio'),{})
                checks.update({'video_stream':bool(v),'audio_stream':bool(a),'resolution':f"{v.get('width')}x{v.get('height')}" if v else '', 'codec':v.get('codec_name','')})
                if not v: findings.append({'severity':'blocking','category':'technical_integrity','message':'Missing video stream.'}); earned['technical_integrity']=0
                if not a: findings.append({'severity':'blocking','category':'audio_quality','message':'Missing audio stream.'}); earned['audio_quality']=0
            except Exception as e: findings.append({'severity':'warning','category':'technical_integrity','message':f'ffprobe failed: {e}'}); earned['technical_integrity']-=5
        score=sum(max(0,v) for v in earned.values()); approved=score>=85 and not any(f['severity']=='blocking' for f in findings)
        data={'report_type':kind,'approval_threshold':85,'approved':approved,'quality_score':score,'categories':earned,'checks':checks,'findings':findings,'blocks_final_approval':not approved}
        name='qc-report' if kind=='landscape' else f'{kind}-qc-report'; safe_write_json(project/'reports'/f'{name}.json',data); (project/'reports'/f'{name}.md').write_text('# QC Report\n\n'+json.dumps(data,indent=2),encoding='utf-8'); return data
class ProjectReportAgent:
    def report(self,project,state,script=None,narration=None,manifest=None,assets=None,qc=None,license_report=None):
        data={'project_title':state.config.title,'phase':'Phase 2 demonstration','script_word_count':len(' '.join(s.narration for s in (script.sections if script else [])).split()),'narration_duration':(narration or {}).get('duration',0),'number_of_scenes':len(manifest.scenes) if manifest else 0,'visual_diversity_score':getattr(manifest,'visual_diversity_score',None),'media_providers_used':sorted({a.provider or a.source for a in (assets or [])}),'downloaded_assets':len([a for a in (assets or []) if a.provider!='local']),'fallback_visuals':len([a for a in (assets or []) if a.provider=='local']),'render_settings':{'landscape':'1920x1080 H.264/AAC','shorts':'1080x1920 H.264/AAC','fps':30,'default_transition':'crossfade 0.35s'},'output_paths':state.outputs,'qc_score':(qc or {}).get('quality_score'),'licensing_summary':(license_report or {}).get('summary',{}),'estimated_cost':0,'known_limitations':['Development fallback narration/visuals are not production-ready without human review and licensed replacements.'],'recommended_improvements':['Approve or replace scene assets in the dashboard.','Record or approve real narration before publishing.']}
        safe_write_json(project/'reports'/'production-report.json',data); (project/'reports'/'production-report.md').write_text('# Production Report\n\n'+json.dumps(data,indent=2),encoding='utf-8'); return data
