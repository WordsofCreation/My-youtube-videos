from __future__ import annotations
from pathlib import Path
import json
DEFAULT_PRESETS={
 'rustic-culinary':{'brand_name':'Chef Scott’s Recipe Table','theme':'Rustic Culinary','tagline':'Practical recipes for real kitchens','primary_font':'DejaVu Sans','secondary_font':'DejaVu Sans','safe_margins':{'x':96,'y':72},'logo_position':'top-right','logo_size':0.12,'default_call_to_action':'Subscribe for practical chef-tested recipes.','default_transition':'crossfade','subtitle_layout':'landscape_bottom','thumbnail_layout':'warm_hero'},
 'clean-instructional':{'brand_name':'Chef Scott’s Recipe Table','theme':'Clean Instructional','tagline':'Clear culinary systems','primary_font':'DejaVu Sans','secondary_font':'DejaVu Sans','safe_margins':{'x':110,'y':80},'logo_position':'bottom-right','logo_size':0.10,'default_call_to_action':'Save this lesson for your next batch.','default_transition':'crossfade','subtitle_layout':'clean_lower','thumbnail_layout':'high_contrast'},
 'pacific-northwest':{'brand_name':'Chef Scott’s Recipe Table','theme':'Pacific Northwest','tagline':'Seasonal food, scalable technique','primary_font':'DejaVu Sans','secondary_font':'DejaVu Sans','safe_margins':{'x':100,'y':76},'logo_position':'top-left','logo_size':0.11,'default_call_to_action':'Follow for more Northwest kitchen notes.','default_transition':'crossfade','subtitle_layout':'soft_panel','thumbnail_layout':'cool_natural'}}
class BrandTemplateAgent:
    def ensure_defaults(self,root=Path('branding')):
        root.mkdir(exist_ok=True)
        for slug,data in DEFAULT_PRESETS.items():
            p=root/f'{slug}.json'
            if not p.exists(): p.write_text(json.dumps(data|{'website_url':'','intro_text':data['brand_name'],'outro_text':data['default_call_to_action'],'title_layout':'centered','lower_third_layout':'safe_left','music_enabled_by_default':False,'font_license_notes':'Uses system font fallback; no bundled font license required.'},indent=2),encoding='utf-8')
    def load(self,slug='rustic-culinary',root=Path('branding')):
        self.ensure_defaults(root); return json.loads((root/f'{slug}.json').read_text())
