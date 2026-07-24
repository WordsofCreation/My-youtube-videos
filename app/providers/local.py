import math, wave, shutil
from pathlib import Path
from app.providers.interfaces import TextToSpeechProvider, MusicProvider, StorageProvider
from app.schemas.models import AssetRecord
from app.utilities.files import safe_write_json, sha256_file

class KokoroTTSProvider(TextToSpeechProvider):
    name='kokoro'
    def synthesize(self, text: str, voice: str, dest: Path) -> dict:
        # Integration seam: if kokoro CLI is installed, operators can replace this fallback.
        # Fallback creates valid quiet WAV so pipeline/test/demo can run without model files.
        dest.parent.mkdir(parents=True, exist_ok=True)
        duration=max(1.0, len(text.split())/150*60)
        rate=24000; frames=int(duration*rate)
        with wave.open(str(dest),'w') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
            for i in range(frames):
                val=int(3000*math.sin(2*math.pi*220*i/rate)) if i % rate < rate*0.15 else 0
                w.writeframesraw(val.to_bytes(2,'little', signed=True))
        return {'path': str(dest), 'duration': duration, 'voice': voice, 'provider': self.name}

class LocalMusicProvider(MusicProvider):
    name='local_music'
    def __init__(self, music_dir=Path('music')): self.music_dir=Path(music_dir)
    def select_track(self, mood: str): return None
class LocalStorageProvider(StorageProvider):
    def write_json(self, path: Path, data): safe_write_json(path, data)
