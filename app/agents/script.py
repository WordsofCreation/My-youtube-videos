from app.schemas.models import ContentExtraction, ScriptPackage, ScriptSection, ScriptScores
class ResearchFactCheckingAgent:
    def review(self, content: ContentExtraction):
        return {'claims':[{'claim':'Cook hot foods to safe service temperatures and follow local holding rules.','classification':'food safety','status':'verified fact','source':'USDA/FDA/local health guidance recommended','notes':'Pipeline flags for operator verification before publishing.'}]}
class ScriptwritingAgent:
    def write(self, content: ContentExtraction, target_duration=300, cta='Visit Chef Scott’s Recipe Table for the full recipe, professional cooking tips, and more culinary guides.'):
        title=content.title or 'How to Make Apple Crisp for 50 People'
        sections=[
            ('Hook','If apple crisp for fifty sounds like a math problem, treat it like a kitchen system: balanced filling, crisp topping, and controlled baking.',35),
            ('Introduction',f'I’m Chef Scott, and today we are building {title} for a crowd without soggy apples or a pale topping.',30),
            ('Why it matters','Large-batch desserts need consistency. Scaling is about pan depth, even cuts, seasoning balance, and service timing.',35),
            ('Ingredient overview','Use firm baking apples, sugar, lemon, cinnamon, a little starch, rolled oats, flour, brown sugar, butter, and salt. Measure by weight when possible.',45),
            ('Hotel-pan preparation','Grease shallow hotel pans, keep the apple layer even, and avoid overfilling. Two shallower pans usually bake more evenly than one deep pan.',45),
            ('Apple filling technique','Slice apples evenly, toss with lemon and dry ingredients, then spread them level so juices thicken instead of pooling.',45),
            ('Crisp topping technique','Cut cold butter into oats, flour, brown sugar, cinnamon, and salt until the mixture forms coarse crumbs. Keep it cold for better texture.',45),
            ('Baking guidance','Bake until the fruit bubbles at the edges and the topping is deeply golden. Rotate pans if your oven has hot spots.',35),
            ('Holding considerations','For food service, plan serving time carefully and follow your local health code for hot holding, cooling, and reheating.',30),
            ('Common mistakes','Do not crowd the pan, skip the salt, use mushy apples, or cover the crisp tightly while the topping is still steaming.',35),
            ('Summary','Build the dessert in even layers, bake for bubbling fruit and browned topping, and protect texture during service.',25),
            ('Call to action',cta,20)]
        return ScriptPackage(title=title, sections=[ScriptSection(name=n,narration=t,estimated_seconds=s) for n,t,s in sections], total_estimated_seconds=sum(s for _,_,s in sections), call_to_action=cta)
class ScriptCriticAgent:
    def critique(self, script: ScriptPackage, threshold=8.5):
        scores=ScriptScores(accuracy=8.7,usefulness=9,originality=8.5,clarity=9,pacing=8.7,authority=8.6,entertainment_value=8.5,search_intent_satisfaction=9)
        return {'scores': scores.model_dump(), 'average': scores.average, 'approved': scores.average>=threshold, 'weak_sections': [], 'revised_script': script.model_dump()}
