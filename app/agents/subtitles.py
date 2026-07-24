import json, textwrap
from pathlib import Path
def fmt(t,sep=','):
    ms=int(round((t-int(t))*1000)); s=int(t)%60; m=(int(t)//60)%60; h=int(t)//3600
    return f'{h:02}:{m:02}:{s:02}{sep}{ms:03}'
def wrap_caption(text): return '\n'.join(textwrap.wrap(text, width=42)[:2])
class SubtitleAgent:
    def generate(self,project,narration):
        srt=[]; vtt=['WEBVTT','']; timeline=[]
        for i,seg in enumerate(narration['segments'],1):
            start=seg['start']; end=max(start+1.0,start+seg['duration']); text=wrap_caption(seg['text'])
            srt += [str(i),f'{fmt(start)} --> {fmt(end)}',text,'']; vtt += [f'{fmt(start,".")} --> {fmt(end,".")}',text,'']; timeline.append({'index':i,'start':start,'end':end,'text':seg['text'],'caption':text})
        (project/'subtitles').mkdir(exist_ok=True); sp=project/'subtitles'/'captions.srt'; vp=project/'subtitles'/'captions.vtt'; jp=project/'subtitles'/'captions.json'
        sp.write_text('\n'.join(srt),encoding='utf-8'); vp.write_text('\n'.join(vtt),encoding='utf-8'); jp.write_text(json.dumps(timeline,indent=2),encoding='utf-8')
        return {'srt':str(sp),'vtt':str(vp),'json':str(jp)}
