import argparse, json, re, html, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
FEED='https://suevemente.substack.com/feed'
def safe(v):
    u=urlsplit(v or '')
    return v if u.scheme=='https' and u.netloc else ''
def plain(v): return html.unescape(re.sub(r'<[^>]*>',' ',v or '')).strip()
def parse(raw):
    out=[]
    for n in ET.fromstring(raw).findall('./channel/item'):
        t=lambda k:n.findtext(k,default='').strip()
        link=safe(t('link')); title=t('title'); date=t('pubDate')
        if not link or not title: continue
        parsedate_to_datetime(date)
        image=next((safe(e.get('url','')) for e in n if e.tag.split('}')[-1] in ('enclosure','thumbnail','content') and safe(e.get('url',''))),'')
        if not image:
            content=t('{http://purl.org/rss/1.0/modules/content/}encoded') or t('description')
            m=re.search(r'<img[^>]+src=[\"\']([^\"\']+)',content,re.I); image=safe(html.unescape(m.group(1))) if m else ''
        out.append(dict(title=title,link=link,date=date,desc=plain(t('description'))[:500],image=image))
    if not out: raise ValueError('RSS sin articulos validos')
    return out
def build(items):
    s=(ROOT/'template.html').read_text(); esc=lambda v:html.escape(v,quote=True)
    months='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
    cards=[]
    for x in items:
        d=parsedate_to_datetime(x['date']); date=f'{d.day} de {months[d.month-1]} de {d.year}'
        im=f'<img alt="" loading="lazy" src="{esc(x["image"])}">' if safe(x['image']) else ''
        cards.append(f'<article class="card blogcard">{im}<div class="blogbody"><div class="eyebrow">{date}</div><h3>{esc(x["title"])}</h3><p>{esc(x["desc"][:240])}</p><a href="{esc(x["link"])}" target="_blank" rel="noopener">Leer en Substack ↗</a></div></article>')
    payload=json.dumps(items,ensure_ascii=False).replace('<','\\u003c')
    for k,v in {'@@ARTICLES_JSON@@':payload,'@@ARTICLE_CARDS@@':''.join(cards),'@@ARTICLE_COUNT@@':str(len(items))}.items():
        assert s.count(k)==1,k
        s=s.replace(k,v)
    (ROOT/'index.html').write_text(s)
def main():
    p=argparse.ArgumentParser(); p.add_argument('--rss',type=Path); p.add_argument('--offline',action='store_true'); a=p.parse_args()
    path=ROOT/'data/articles.json'; items=json.loads(path.read_text()); merged={x['link']:x for x in items}
    if not a.offline:
        raw=a.rss.read_bytes() if a.rss else urllib.request.urlopen(urllib.request.Request(FEED,headers={'User-Agent':'SueveMente website RSS reader'}),timeout=40).read()
        for x in parse(raw): merged[x['link']]=x
    items=sorted(merged.values(),key=lambda x:parsedate_to_datetime(x['date']),reverse=True)
    build(items); path.write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n'); print(f'{len(items)} articulos')
if __name__=='__main__': main()
