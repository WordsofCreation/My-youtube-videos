import os, json, urllib.parse, urllib.request
from pathlib import Path
from app.providers.interfaces import StockVideoProvider, StockImageProvider
from app.schemas.models import AssetRecord
from app.utilities.files import sha256_file
class PexelsStockProvider(StockVideoProvider, StockImageProvider):
    name='pexels'
    def __init__(self, api_key=None): self.api_key=api_key or os.getenv('PEXELS_API_KEY')
    def _get(self,url,params):
        if not self.api_key: raise RuntimeError('PEXELS_API_KEY is not configured')
        req=urllib.request.Request(url+'?'+urllib.parse.urlencode(params), headers={'Authorization':self.api_key})
        return json.loads(urllib.request.urlopen(req,timeout=20).read().decode())
    def search_videos(self,query,orientation='landscape',limit=5): return self._get('https://api.pexels.com/videos/search',{'query':query,'orientation':orientation,'per_page':limit}).get('videos',[])
    def search_images(self,query,orientation='landscape',limit=5): return self._get('https://api.pexels.com/v1/search',{'query':query,'orientation':orientation,'per_page':limit}).get('photos',[])
    def download_video(self,item,dest): return _download(max(item.get('video_files') or [], key=lambda f:f.get('width',0)*f.get('height',0), default={}).get('link'), dest,'pexels',item.get('user',{}).get('name',''),item.get('url',''),str(item.get('id','')),'Pexels License')
    def download_image(self,item,dest): return _download(item.get('src',{}).get('large2x') or item.get('src',{}).get('original'), dest,'pexels',item.get('photographer',''),item.get('url',''),str(item.get('id','')),'Pexels License')
class PixabayStockProvider(StockVideoProvider, StockImageProvider):
    name='pixabay'
    def __init__(self, api_key=None): self.api_key=api_key or os.getenv('PIXABAY_API_KEY')
    def _get(self,url,params):
        if not self.api_key: raise RuntimeError('PIXABAY_API_KEY is not configured')
        params['key']=self.api_key; return json.loads(urllib.request.urlopen(url+'?'+urllib.parse.urlencode(params),timeout=20).read().decode())
    def search_videos(self,query,orientation='horizontal',limit=5): return self._get('https://pixabay.com/api/videos/',{'q':query,'per_page':limit}).get('hits',[])
    def search_images(self,query,orientation='horizontal',limit=5): return self._get('https://pixabay.com/api/',{'q':query,'orientation':orientation,'per_page':limit}).get('hits',[])
    def download_video(self,item,dest):
        vids=item.get('videos',{}); best=vids.get('large') or vids.get('medium') or vids.get('small') or {}; return _download(best.get('url'),dest,'pixabay',item.get('user',''),item.get('pageURL',''),str(item.get('id','')),'Pixabay Content License')
    def download_image(self,item,dest): return _download(item.get('largeImageURL'),dest,'pixabay',item.get('user',''),item.get('pageURL',''),str(item.get('id','')),'Pixabay Content License')
def _download(url,dest,source,creator,source_url,asset_id,license_name):
    if not url: raise RuntimeError('No downloadable URL returned')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with urllib.request.urlopen(url,timeout=30) as r, dest.open('wb') as f:
        total=0
        while True:
            chunk=r.read(65536)
            if not chunk: break
            total+=len(chunk)
            if total>200_000_000: raise RuntimeError('download exceeds safety limit')
            f.write(chunk)
    return AssetRecord(filename=str(dest),source=source,creator=creator,source_url=source_url,asset_id=asset_id,license=license_name,commercial_use_status='allowed per provider terms; verify current terms',checksum=sha256_file(dest))
