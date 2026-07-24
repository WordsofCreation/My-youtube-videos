from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path
from app.schemas.models import AssetRecord

class StockVideoProvider(ABC):
    name: str
    @abstractmethod
    def search_videos(self, query: str, orientation: str="landscape", limit: int=5) -> list[dict]: ...
    @abstractmethod
    def download_video(self, item: dict, dest: Path) -> AssetRecord: ...
class StockImageProvider(ABC):
    name: str
    @abstractmethod
    def search_images(self, query: str, orientation: str="landscape", limit: int=5) -> list[dict]: ...
    @abstractmethod
    def download_image(self, item: dict, dest: Path) -> AssetRecord: ...
class TextToSpeechProvider(ABC):
    name: str
    @abstractmethod
    def synthesize(self, text: str, voice: str, dest: Path) -> dict: ...
class MusicProvider(ABC):
    name: str
    @abstractmethod
    def select_track(self, mood: str) -> AssetRecord | None: ...
class ImageGenerationProvider(ABC): pass
class VideoGenerationProvider(ABC): pass
class LanguageModelProvider(ABC): pass
class StorageProvider(ABC):
    @abstractmethod
    def write_json(self, path: Path, data) -> None: ...
