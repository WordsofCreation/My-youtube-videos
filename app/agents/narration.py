import re, subprocess, shutil, wave
from pathlib import Path
from app.schemas.models import ScriptPackage
from app.utilities.files import safe_write_json
class NarrationAgent:
    def __init__(self,provider,pronunciations=None): self.provider=provider; self.pronunciations=pronunciations or {'Worcestershire':'WUSS-ter-sher','mirepoix':'meer-PWAH','roux':'roo','aioli':'eye-OH-lee'}
    def apply_pronunciations(self,text):
        for k,v in self.pronunciations.items(): text=re.sub(rf'\b{re.escape(k)}\b',v,text,flags=re.I)
        return text
    def segment_script(self,script,max_words=80):
        chunks=[]
        for sec in script.sections:
            words=sec.narration.split()
            for i in range(0,len(words),max_words): chunks.append({'section':sec.name,'text':' '.join(words[i:i+max_words])})
        return chunks
    def generate(self,project,script,voice='af_heart'):
        (project/'narration').mkdir(exist_ok=True); safe_write_json(project/'narration'/'pronunciations.yaml',{'pronunciations':self.pronunciations})
        timings=[]; start=0.0; paths=[]
        for i,seg in enumerate(self.segment_script(script),1):
            text=self.apply_pronunciations(seg['text']); res=self.provider.synthesize(text,voice,project/'narration'/f'segment-{i:03}.wav'); paths.append(res['path']); timings.append({'segment':i,'section':seg['section'],'start':round(start,3),'duration':round(res['duration'],3),'text':seg['text'],'path':res['path'],'development_fallback':res.get('development_fallback',False)}); start+=res['duration']+0.25
        out=project/'narration'/'narration.wav'; self._concat(paths,out)
        data={'segments':timings,'narration_file':str(out),'duration':round(start,3),'voice':voice,'provider':self.provider.name,'development_fallback':any(t['development_fallback'] for t in timings)}; safe_write_json(project/'narration'/'timings.json',data); return data
    def _concat(self,paths,out):
        if not paths: return
        with wave.open(paths[0],'rb') as first:
            params=first.getparams(); frames=[first.readframes(first.getnframes())]
        silence=b'\x00\x00'*int(params.framerate*0.25)
        for p in paths[1:]:
            with wave.open(p,'rb') as w: frames += [silence,w.readframes(w.getnframes())]
        with wave.open(str(out),'wb') as o: o.setparams(params); [o.writeframes(f) for f in frames]
class AudioDirectorAgent:
    def mix(self,project,narration):
        out=project/'audio'/'final-audio.json'; safe_write_json(out,{'narration':narration.get('narration_file'),'music_enabled':False,'processing':['normalize planned','fade-in/out planned'],'licensing':[]}); return str(out)
