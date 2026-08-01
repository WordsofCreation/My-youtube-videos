from __future__ import annotations
from pathlib import Path
import json, subprocess, shutil
from app.utilities.files import safe_write_json
class BackgroundMusicAgent:
    def build_mix_command(self,narration:Path,music:Path,output:Path,duration:float,duck_db:int=-22):
        return ['ffmpeg','-y','-i',str(narration),'-stream_loop','-1','-i',str(music),'-filter_complex',f'[1:a]volume={duck_db}dB,afade=t=in:st=0:d=2,afade=t=out:st={max(0,duration-3):.2f}:d=3[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1:LRA=11[a]','-map','[a]','-c:a','aac','-ar','48000','-shortest',str(output)]
class AudioQualityAgent:
    def inspect(self,project:Path,audio_file:str|Path='',expected_duration:float=0):
        p=Path(audio_file) if audio_file else None; findings=[]; checks={'file_exists':bool(p and p.exists()),'ffprobe_available':shutil.which('ffprobe') is not None}; score=100
        if not checks['file_exists']: findings.append({'severity':'blocking','message':'Missing narration or mixed audio file.'}); score-=40
        if checks['file_exists'] and checks['ffprobe_available']:
            try:
                meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)],text=True)); streams=[s for s in meta.get('streams',[]) if s.get('codec_type')=='audio']; dur=float(meta.get('format',{}).get('duration',0)); checks.update({'audio_stream':bool(streams),'duration':dur,'sample_rate':streams[0].get('sample_rate') if streams else None,'channels':streams[0].get('channels') if streams else 0,'duration_matches_expected':not expected_duration or abs(dur-expected_duration)<3})
                if not streams: findings.append({'severity':'blocking','message':'No audio stream found.'}); score-=30
                if expected_duration and abs(dur-expected_duration)>=3: findings.append({'severity':'warning','message':'Audio duration differs from expected narration timeline.'}); score-=10
            except Exception as e: findings.append({'severity':'warning','message':f'ffprobe audio inspection failed: {e}'}); score-=10
        data={'quality_score':max(0,score),'approved':score>=85 and not any(f['severity']=='blocking' for f in findings),'checks':checks,'findings':findings,'pronunciation_review_required':['Kokoro/local fallback pronunciations require human review unless marked approved.'],'limitations':'Automated loudness is approximate unless FFmpeg ebur128/loudnorm first-pass analysis is performed.'}
        safe_write_json(project/'reports'/'audio-qc-report.json',data); return data
