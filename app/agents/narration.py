import re
from pathlib import Path
from app.schemas.models import ScriptPackage
class NarrationAgent:
    pronunciations={'mirepoix':'meer-pwah','roux':'roo','sous vide':'soo veed','Worcestershire':'woos-ter-sher','gnocchi':'nyoh-kee','aioli':'eye-oh-lee','bouillabaisse':'boo-yah-bess','charcuterie':'shar-koo-tuh-ree','quinoa':'keen-wah','chipotle':'chih-poht-lay'}
    def __init__(self, provider): self.provider=provider
    def segment_script(self, script: ScriptPackage, max_words=80):
        chunks=[]
        for sec in script.sections:
            words=sec.narration.split()
            for i in range(0,len(words),max_words): chunks.append({'section':sec.name,'text':' '.join(words[i:i+max_words])})
        return chunks
    def generate(self, project: Path, script: ScriptPackage, voice='af_heart'):
        timings=[]; start=0.0; texts=[]
        for i,seg in enumerate(self.segment_script(script),1):
            text=seg['text']; texts.append(text)
            res=self.provider.synthesize(text, voice, project/'narration'/f'segment-{i}.wav')
            timings.append({'segment':i,'start':start,'duration':res['duration'],'text':text}); start+=res['duration']
        joined=project/'narration'/'narration.txt'; joined.write_text('\n'.join(texts), encoding='utf-8')
        return {'segments':timings,'narration_text':str(joined),'duration':start}
class AudioDirectorAgent:
    def mix(self, project: Path, narration):
        out=project/'audio'/'final-audio.txt'; out.write_text('Audio mix plan uses narration with optional licensed local music.\n',encoding='utf-8'); return str(out)
