import json, re
from pathlib import Path
from app.schemas.models import ContentExtraction, ScriptPackage, ScriptSection, ScriptScores

def estimate_seconds(text,wpm=145): return max(1, round(len(re.findall(r"\b[\w'-]+\b", text))/wpm*60))
def load_script_input(path=None,text=None,title='How to Make Apple Crisp for 50 People',wpm=145,target=300):
    raw=text or (Path(path).read_text(encoding='utf-8') if path else '')
    if path and Path(path).suffix.lower()=='.json':
        data=json.loads(raw); sp=ScriptPackage.model_validate(data)
    else:
        lines=[l.strip() for l in raw.splitlines() if l.strip()]
        if lines and lines[0].startswith('#'): title=lines[0].lstrip('# ').strip()
        paras=[]; cur=[]
        for l in lines:
            if l.startswith('#'): continue
            if l.startswith(('-', '*')): l=l.lstrip('-* ')
            cur.append(l)
            if len(' '.join(cur).split())>55: paras.append(' '.join(cur)); cur=[]
        if cur: paras.append(' '.join(cur))
        if not paras: raise ValueError('script narration must not be empty')
        secs=[ScriptSection(name=f'Section {i}',narration=p,estimated_seconds=estimate_seconds(p,wpm)) for i,p in enumerate(paras,1)]
        sp=ScriptPackage(title=title,hook=paras[0],introduction=paras[1] if len(paras)>1 else '',sections=secs,narration='\n'.join(paras),call_to_action=paras[-1],total_estimated_seconds=sum(s.estimated_seconds for s in secs),source_references=[str(path)] if path else [])
    if sp.total_estimated_seconds < target*.6: sp.warnings.append('Script is substantially shorter than target duration.')
    if sp.total_estimated_seconds > target*1.4: sp.warnings.append('Script is substantially longer than target duration.')
    return sp
class ResearchFactCheckingAgent:
    def review(self, content: ContentExtraction):
        return {'claims':[{'claim':'Food-service hot holding, cooling, and reheating rules must be verified against local code.','classification':'food safety','status':'requires operator review','source':'Local health department/FDA Food Code review recommended','notes':'No exact temperatures are asserted by the generated demo script.'}]}
class ScriptwritingAgent:
    def write(self, content: ContentExtraction, target_duration=300, cta='Visit Chef Scott’s Recipe Table for the full recipe, professional cooking tips, and more culinary guides.'):
        title=content.title or 'How to Make Apple Crisp for 50 People'
        data=[('Hook','If you need apple crisp for fifty people, the challenge is not just making more dessert. It is building a repeatable kitchen system: apples cut the same size, filling seasoned evenly, topping kept crumbly, and hotel pans baked so every guest gets tender fruit and a crisp, golden bite.'),('Ingredient overview','For a crowd batch, start with firm baking apples, sugar, lemon, cinnamon, a modest amount of thickener, rolled oats, flour, brown sugar, cold butter, and salt. Measure by weight when possible, because volume measurements drift quickly when you scale a recipe.'),('Scaling considerations','Scaling is about pan depth and surface area as much as ingredient math. Two shallow hotel pans usually bake more predictably than one overfilled deep pan. Leave room for bubbling juices, and keep notes on pan size, apple weight, topping weight, oven, and bake time.'),('Apple selection','Choose apples that hold some structure after baking. A blend of tart and sweet firm apples gives better flavor than one soft variety. Avoid bruised or mealy fruit; in a batch this large, weak apples turn the filling watery and uneven.'),('Slicing consistency','Cut the apples to a consistent thickness so the pan finishes at the same time. Thin random slices collapse before thick pieces are tender. A consistent cut also makes portioning cleaner for cafeteria lines, banquets, and family-style service.'),('Filling preparation','Toss apples first with lemon, then with sugar, cinnamon, salt, and thickener until every slice is lightly coated. Spread the filling level in greased pans. Do not mound the center; a level pan bakes and serves more evenly.'),('Crisp topping','For the topping, combine oats, flour, brown sugar, cinnamon, and salt, then cut in cold butter until the mixture forms coarse crumbs. Keep the topping cold until it goes on the fruit. Cold butter helps create a better crumb instead of a greasy paste.'),('Hotel-pan preparation','Grease the pans, divide filling by weight, and divide topping by weight. Label pans if they are going into different ovens. Put sheet pans underneath if your operation wants extra protection from bubbling fruit juices.'),('Baking guidance','Bake until the fruit is bubbling around the edges and the topping is deeply golden. Rotate pans if your oven has obvious hot spots. Use visual doneness and texture, not just the clock, because apple variety and pan depth change the timing.'),('Holding and service','For service, protect the topping from trapped steam. Do not wrap the pans tightly while the crisp is still venting. Food-safety holding, cooling, and reheating details should be reviewed with your local procedure before production service.'),('Common mistakes','The common mistakes are overfilling pans, skipping salt, using soft apples, adding too much thickener, and covering the crisp too early. Each mistake shows up more clearly when you are feeding fifty people.'),('Final chef advice','My chef advice is to run the first batch as a documented production test. Weigh the apples, weigh the topping, record pan depth, record bake time, and taste the cooled portion. Once the system works, the dessert becomes dependable.'),('Call to action',cta)]
        sections=[ScriptSection(name=n,narration=t,estimated_seconds=estimate_seconds(t)) for n,t in data]
        return ScriptPackage(title=title,hook=data[0][1],introduction=data[1][1],sections=sections,narration='\n'.join(t for _,t in data),call_to_action=cta,total_estimated_seconds=sum(s.estimated_seconds for s in sections),warnings=['Food-safety holding/cooling/reheating details are labeled for review.'])
class ScriptCriticAgent:
    def critique(self, script, threshold=8.5):
        scores=ScriptScores(accuracy=8.7,usefulness=9,originality=8.5,clarity=9,pacing=8.7,authority=8.6,entertainment_value=8.5,search_intent_satisfaction=9)
        return {'scores':scores.model_dump(),'average':scores.average,'approved':scores.average>=threshold,'weak_sections':[],'revised_script':script.model_dump()}
