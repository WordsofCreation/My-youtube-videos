from __future__ import annotations
from enum import Enum
from pathlib import Path
from pydantic import BaseModel, Field, HttpUrl, field_validator

class StepStatus(str, Enum):
    pending="pending"; running="running"; complete="complete"; failed="failed"; approved="approved"

class ContentExtraction(BaseModel):
    title: str = ""
    summary: str = ""
    ingredients: list[str] = Field(default_factory=list)
    instructions: list[str] = Field(default_factory=list)
    techniques: list[str] = Field(default_factory=list)
    tips: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    source_url: str = ""
    source_name: str = ""

class FactClaim(BaseModel):
    claim: str
    classification: str
    status: str
    source: str = ""
    notes: str = ""

class ScriptSection(BaseModel):
    name: str
    narration: str
    estimated_seconds: int

class ScriptPackage(BaseModel):
    title: str
    sections: list[ScriptSection]
    total_estimated_seconds: int
    call_to_action: str

class ScriptScores(BaseModel):
    accuracy: float; usefulness: float; originality: float; clarity: float; pacing: float; authority: float; entertainment_value: float; search_intent_satisfaction: float
    @property
    def average(self) -> float:
        return sum(self.model_dump().values()) / 8

class Scene(BaseModel):
    scene_id: int
    start_time: float
    duration: float
    narration: str
    visual_type: str = "stock_video"
    search_queries: list[str] = Field(default_factory=list)
    fallback_visual: str = "title_card"
    onscreen_text: str = ""
    transition_in: str = "cut"
    transition_out: str = "crossfade"
    priority: str = "normal"
    asset_path: str | None = None

class SceneManifest(BaseModel):
    project_id: str
    scenes: list[Scene]
    aspect_ratio_safe: bool = True
    @field_validator('scenes')
    @classmethod
    def non_empty(cls, v):
        if not v: raise ValueError('scene manifest must contain at least one scene')
        return v

class AssetRecord(BaseModel):
    filename: str
    source: str
    creator: str = ""
    source_url: str = ""
    asset_id: str = ""
    license: str
    attribution_requirement: str = "record source URL"
    commercial_use_status: str = "unknown"
    modification_status: str = "trimmed/scaled for video"
    project_usage: str = ""
    checksum: str = ""

class ProjectConfig(BaseModel):
    project_id: str
    title: str
    slug: str
    audience: str
    tone: str
    target_duration: int
    output_format: str = "landscape_and_short"
    automatic: bool = False
    created_at: str

class ProjectState(BaseModel):
    config: ProjectConfig
    status: dict[str, StepStatus] = Field(default_factory=dict)
    outputs: dict[str, str] = Field(default_factory=dict)
    approvals: dict[str, bool] = Field(default_factory=dict)
