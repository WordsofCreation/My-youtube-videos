from __future__ import annotations
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class ScenePurpose(str, Enum):
    hook='hook'; introduction='introduction'; ingredient_overview='ingredient_overview'; process_demonstration='process_demonstration'; technique_explanation='technique_explanation'; equipment_detail='equipment_detail'; warning='warning'; common_mistake='common_mistake'; chef_tip='chef_tip'; transition='transition'; summary='summary'; call_to_action='call_to_action'; branded_outro='branded_outro'

class AssetState(str, Enum):
    pending='pending'; recommended='recommended'; approved='approved'; rejected='rejected'; downloaded='downloaded'; missing='missing'; replaced='replaced'; unlicensed='unlicensed'

class FocalPoint(BaseModel):
    x: float = 0.5; y: float = 0.45

class LicenseMetadata(BaseModel):
    license: str = ''; creator: str = ''; source_url: str = ''; attribution_requirement: str = 'verify before publishing'; commercial_use_status: str = 'unknown'; usage_notes: str = ''

class AssetCandidate(BaseModel):
    candidate_id: str; provider: str; asset_id: str = ''; creator: str = ''; source_url: str = ''; local_preview_path: str = ''; local_full_resolution_path: str = ''; width: int | None = None; height: int | None = None; duration: float | None = None; orientation: str = 'unknown'; relevance_score: float = 0; technical_score: float = 0; continuity_score: float = 0; duplicate_penalty: float = 0; final_ranking_score: float = 0; license_metadata: LicenseMetadata = Field(default_factory=LicenseMetadata); approval_status: AssetState = AssetState.pending; rejection_reason: str = ''; reasoning: list[str] = Field(default_factory=list); concerns: list[str] = Field(default_factory=list); user_provided: bool = False; original_filename: str = ''

class StepStatus(str, Enum):
    pending='pending'; running='running'; complete='complete'; failed='failed'; approved='approved'; blocked='blocked'

class CostRecord(BaseModel):
    estimated: float = 0
    actual: float = 0

class ProjectPhaseState(BaseModel):
    project_id: str
    slug: str
    title: str
    status: str = 'active'
    created_at: str
    updated_at: str
    source_type: str = ''
    source_path: str = ''
    target_duration_seconds: int = 300
    target_aspect_ratio: str = '16:9'
    current_stage: str = ''
    completed_stages: list[str] = Field(default_factory=list)
    failed_stages: list[dict] = Field(default_factory=list)
    stage_timestamps: dict[str, str] = Field(default_factory=dict)
    approvals: dict[str, bool] = Field(default_factory=dict)
    outputs: dict[str, str] = Field(default_factory=dict)
    cost: CostRecord = Field(default_factory=CostRecord)
    errors: list[dict] = Field(default_factory=list)

class ContentExtraction(BaseModel):
    title: str = ''; summary: str = ''; ingredients: list[str] = Field(default_factory=list); instructions: list[str] = Field(default_factory=list); techniques: list[str] = Field(default_factory=list); tips: list[str] = Field(default_factory=list); warnings: list[str] = Field(default_factory=list); source_url: str = ''; source_name: str = ''
class FactClaim(BaseModel):
    claim: str; classification: str; status: str; source: str = ''; notes: str = ''
class ScriptSection(BaseModel):
    name: str; narration: str; estimated_seconds: int
class ScriptPackage(BaseModel):
    title: str; hook: str = ''; introduction: str = ''; sections: list[ScriptSection]; narration: str = ''; call_to_action: str; total_estimated_seconds: int; source_references: list[str] = Field(default_factory=list); warnings: list[str] = Field(default_factory=list)
    @field_validator('sections')
    @classmethod
    def has_narration(cls, v):
        if not v or not ' '.join(s.narration for s in v).strip(): raise ValueError('script narration must not be empty')
        return v
class ScriptScores(BaseModel):
    accuracy: float; usefulness: float; originality: float; clarity: float; pacing: float; authority: float; entertainment_value: float; search_intent_satisfaction: float
    @property
    def average(self): return sum(self.model_dump().values())/8
class Scene(BaseModel):
    scene_id: int; sequence: int | None = None; start_time: float = 0; duration: float = 8; estimated_duration_seconds: float | None = None; narration: str = ''; narration_text: str | None = None
    purpose: ScenePurpose = ScenePurpose.process_demonstration; visual_strategy: str = 'stock_video'; visual_type: str = 'stock_video'; primary_subject: str = ''; action: str = ''; camera_angle: str = 'medium'; search_queries: list[str] = Field(default_factory=list); fallback_queries: list[str] = Field(default_factory=list); negative_terms: list[str] = Field(default_factory=list); fallback_visual: str = 'title_card'
    onscreen_text: str = ''; on_screen_text: str | None = None; overlay_type: str = ''; transition: str = 'crossfade'; transition_in: str = 'cut'; transition_out: str = 'crossfade'; motion_style: str = 'natural'; continuity_group: str = ''; priority: str = 'normal'; stock_risk_notes: list[str] = Field(default_factory=list); user_footage_recommended: bool = False; focal_point: FocalPoint = Field(default_factory=FocalPoint); portrait_strategy: str = 'center_crop'; approval_status: str = 'pending'; asset_status: str = 'pending'; selected_asset: dict | None = None; asset_path: str | None = None
    def model_post_init(self, __context):
        if self.sequence is None: self.sequence=self.scene_id
        if self.estimated_duration_seconds is None: self.estimated_duration_seconds=self.duration
        if self.narration_text is None: self.narration_text=self.narration
        if self.on_screen_text is None: self.on_screen_text=self.onscreen_text
class SceneManifest(BaseModel):
    project_id: str; scenes: list[Scene]; aspect_ratio_safe: bool = True; total_duration_seconds: float = 0; visual_diversity_score: float = 0; planning_notes: list[str] = Field(default_factory=list)
    @field_validator('scenes')
    @classmethod
    def non_empty(cls,v):
        if not v: raise ValueError('scene manifest must contain at least one scene')
        return v
    def model_post_init(self, __context):
        if not self.total_duration_seconds: self.total_duration_seconds=sum(s.duration for s in self.scenes)
class AssetRecord(BaseModel):
    filename: str; source: str; provider: str | None = None; creator: str = ''; source_url: str = ''; download_url: str = ''; asset_id: str = ''; license: str; license_notes: str = ''; attribution_requirement: str = 'record source URL'; commercial_use_status: str = 'unknown'; modification_status: str = 'trimmed/scaled for video'; project_usage: str = ''; checksum: str = ''; width: int | None = None; height: int | None = None; duration: float | None = None; file_size: int | None = None; download_timestamp: str = ''
class ProjectConfig(BaseModel):
    project_id: str; title: str; slug: str; audience: str; tone: str; target_duration: int; output_format: str = 'landscape_and_short'; automatic: bool = False; created_at: str
class ProjectState(BaseModel):
    config: ProjectConfig; status: dict[str, StepStatus] = Field(default_factory=dict); outputs: dict[str,str] = Field(default_factory=dict); approvals: dict[str,bool] = Field(default_factory=dict); phase: ProjectPhaseState | None = None
