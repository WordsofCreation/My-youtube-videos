from pydantic import BaseModel, Field

class BrandSettings(BaseModel):
    brand_name: str = "Chef Scott’s Recipe Table"
    logo_path: str | None = None
    intro_text: str = "Chef Scott’s Recipe Table"
    outro_text: str = "Visit Chef Scott’s Recipe Table for the full recipe, professional cooking tips, and more culinary guides."
    font: str = "DejaVu Sans"
    style: list[str] = Field(default_factory=lambda: ["Professional", "Culinary", "Warm", "Educational", "Rustic but clean", "Pacific Northwest influence"])
    subtitle_style: dict = Field(default_factory=lambda: {"font_size": 42, "box": True, "position": "bottom"})
    target_audience: str = "home cooks and food-service cooks"
    default_narration_voice: str = "af_heart"
    video_duration: int = 300
    resolution: tuple[int, int] = (1920, 1080)
    short_resolution: tuple[int, int] = (1080, 1920)
    frame_rate: int = 30
    music_volume: float = 0.12
    narration_volume: float = 1.0
    maximum_asset_downloads: int = 3
    maximum_retries: int = 3
    api_rate_limits: dict = Field(default_factory=lambda: {"pexels_per_hour": 180, "pixabay_per_hour": 100})
    paid_provider_budget: float = 0.0
    quality_threshold: float = 8.5

def default_settings() -> BrandSettings:
    return BrandSettings()
