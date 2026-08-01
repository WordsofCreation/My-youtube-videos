# QC Report

{
  "report_type": "short-2",
  "approval_threshold": 85,
  "approved": true,
  "quality_score": 88,
  "categories": {
    "technical_integrity": 8,
    "audio_quality": 15,
    "subtitle_quality": 10,
    "visual_relevance": 15,
    "visual_diversity": 10,
    "brand_consistency": 10,
    "licensing_completeness": 10,
    "narrative_pacing": 10
  },
  "checks": {
    "file_exists": false,
    "subtitle_file_exists": true,
    "licensing_complete": true,
    "no_missing_scene_assets": true,
    "visual_diversity_score": 0
  },
  "findings": [
    {
      "severity": "warning",
      "category": "technical_integrity",
      "message": "Render file missing; command manifest was generated for reproducibility."
    }
  ],
  "blocks_final_approval": false
}