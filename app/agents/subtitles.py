import json, textwrap
from pathlib import Path
def fmt(t,sep=','):
    ms=int(round((t-int(t))*1000)); s=int(t)%60; m=(int(t)//60)%60; h=int(t)//3600
    return f'{h:02}:{m:02}:{s:02}{sep}{ms:03}'
def wrap_caption(text, width=42): return '\n'.join(textwrap.wrap(text, width=width)[:2])
SUBTITLE_PRESETS={'landscape':{'position':'bottom-center','font_size':42,'safe_bottom_margin':90,'max_lines':2,'width':42},'vertical':{'position':'lower-middle','font_size':64,'safe_bottom_margin':360,'max_lines':2,'width':24},'keyword_highlight':{'mode':'keyword','background':'strong_panel'}}
class SubtitleAgent:
    def preset(self,name='landscape'): return SUBTITLE_PRESETS.get(name,SUBTITLE_PRESETS['landscape'])
    def generate(self,project,narration,preset='landscape',filename='captions'):
        srt=[]; vtt=['WEBVTT','']; timeline=[]
        for i,seg in enumerate(narration['segments'],1):
            start=seg['start']; end=max(start+1.0,start+seg['duration']); text=wrap_caption(seg['text'], self.preset(preset).get('width',42))
            srt += [str(i),f'{fmt(start)} --> {fmt(end)}',text,'']; vtt += [f'{fmt(start,".")} --> {fmt(end,".")}',text,'']; timeline.append({'index':i,'start':start,'end':end,'text':seg['text'],'caption':text})
        (project/'subtitles').mkdir(exist_ok=True); sp=project/'subtitles'/f'{filename}.srt'; vp=project/'subtitles'/f'{filename}.vtt'; jp=project/'subtitles'/f'{filename}.json'
        sp.write_text('\n'.join(srt),encoding='utf-8'); vp.write_text('\n'.join(vtt),encoding='utf-8'); jp.write_text(json.dumps({'preset':self.preset(preset),'timeline':timeline},indent=2),encoding='utf-8'); (project/'subtitles'/f'{filename}-preview.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360"><rect width="100%" height="100%" fill="#222"/><text x="320" y="250" fill="#fff4df" text-anchor="middle" font-size="28">Subtitle preview</text></svg>',encoding='utf-8')
        return {'srt':str(sp),'vtt':str(vp),'json':str(jp)}
