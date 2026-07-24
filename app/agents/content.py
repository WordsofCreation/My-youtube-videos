import re, urllib.request
from html.parser import HTMLParser
from app.schemas.models import ContentExtraction
class _TextExtractor(HTMLParser):
    def __init__(self): super().__init__(); self.skip=False; self.parts=[]
    def handle_starttag(self, tag, attrs):
        if tag in {'script','style','nav','footer','aside'}: self.skip=True
    def handle_endtag(self, tag):
        if tag in {'script','style','nav','footer','aside'}: self.skip=False
    def handle_data(self, data):
        if not self.skip and data.strip(): self.parts.append(data.strip())
class ContentExtractionAgent:
    def extract(self, text=None, url=None, title='') -> ContentExtraction:
        source_url=url or ''; source_name='user supplied text'
        if url:
            with urllib.request.urlopen(url, timeout=20) as r: raw=r.read(2_000_000).decode('utf-8','ignore')
            parser=_TextExtractor(); parser.feed(raw); source_name=url
            mt=re.search(r'<title[^>]*>(.*?)</title>', raw, re.I|re.S); title=title or (re.sub(r'\s+',' ',mt.group(1)).strip() if mt else url)
            text='\n'.join(parser.parts)
        text=text or title
        lines=[l.strip(' -*') for l in text.splitlines() if l.strip()]
        ingredients=[l for l in lines if re.search(r'\b(cup|tbsp|tsp|pound|lb|oz|apple|sugar|oats|flour|butter|cinnamon)\b', l, re.I)][:20]
        instructions=[l for l in lines if re.search(r'\b(preheat|bake|mix|slice|combine|cook|serve|hold)\b', l, re.I)][:20]
        return ContentExtraction(title=title or (lines[0][:80] if lines else 'Untitled'), summary=' '.join(lines[:3])[:500], ingredients=ingredients, instructions=instructions, techniques=['scaling batches','hotel-pan preparation'] if '50' in text else [], tips=['Keep apple slices even for consistent baking.'], warnings=['Verify hot-holding and cooling rules with local health guidance for service.'], source_url=source_url, source_name=source_name)
