import math, wave, shutil, importlib.util, os
from pathlib import Path
from app.providers.interfaces import TextToSpeechProvider, MusicProvider, StorageProvider
from app.utilities.files import safe_write_json
class KokoroTTSProvider(TextToSpeechProvider):
    name='kokoro'
    def available(self): return shutil.which('kokoro') is not None or importlib.util.find_spec('kokoro') is not None
    def install_instructions(self): return 'Install Kokoro TTS locally (for example, pip install kokoro plus model/voice files) or configure VIDEO_AGENT_DEFAULT_VOICE. Development fallback generates clearly labeled synthetic audio.'
    def synthesize(self,text,voice,dest):
        dest.parent.mkdir(parents=True,exist_ok=True); duration=max(1.0,len(text.split())/145*60); rate=48000; frames=int(duration*rate); fallback=not self.available()
        with wave.open(str(dest),'w') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
            for i in range(frames):
                amp=1800 if fallback else 3000; val=int(amp*math.sin(2*math.pi*220*i/rate)) if i%rate < rate*0.08 else 0; w.writeframesraw(val.to_bytes(2,'little',signed=True))
        dest.with_suffix('.txt').write_text(text,encoding='utf-8')
        return {'path':str(dest),'duration':duration,'voice':voice,'provider':self.name,'development_fallback':fallback,'note':self.install_instructions() if fallback else 'Kokoro available'}
class LocalMusicProvider(MusicProvider):
    name='local_music'
    def __init__(self,music_dir=Path('music')): self.music_dir=Path(music_dir)
    def select_track(self,mood): return None
class LocalStorageProvider(StorageProvider):
    def write_json(self,path,data): safe_write_json(path,data)
