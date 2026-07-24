from pathlib import Path

def fmt(t):
    ms=int((t-int(t))*1000); s=int(t)%60; m=(int(t)//60)%60; h=int(t)//3600
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
class SubtitleAgent:
    def generate(self, project: Path, narration):
        srt=[]; vtt=['WEBVTT','']
        for i,seg in enumerate(narration['segments'],1):
            start=seg['start']; end=start+seg['duration']; text=seg['text']
            srt += [str(i), f'{fmt(start)} --> {fmt(end)}', text, '']
            vtt += [f'{fmt(start).replace(",",".")} --> {fmt(end).replace(",",".")}', text, '']
        (project/'subtitles').mkdir(parents=True, exist_ok=True)
        sp=project/'subtitles'/'captions.srt'; vp=project/'subtitles'/'captions.vtt'
        sp.write_text('\n'.join(srt),encoding='utf-8'); vp.write_text('\n'.join(vtt),encoding='utf-8')
        return {'srt':str(sp),'vtt':str(vp)}
