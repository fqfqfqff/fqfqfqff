from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen
import json, re, os, datetime, xml.etree.ElementTree as ET

user = 'fqfqfqff'
def fetch(url):
    headers = {'User-Agent':'profile-calendar'}
    if url.startswith('https://api.github.com/') and os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    return urlopen(Request(url, headers=headers),timeout=30).read().decode()

root = Path(__file__).resolve().parents[1] / 'assets'
def save(name,w,h,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>text{{font-family:Arial,sans-serif;fill:#f0f6fc}}.muted{{fill:#a7b6cb}}.accent{{fill:#59e5c4}}</style>{body}</svg>'
    ET.fromstring(svg)
    (root/(name+'.svg')).write_text(svg,encoding='utf8')
def text(x,y,s,size,cls='',weight=400):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}">{s}</text>'
def box(w,h):
    return f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="#101620" stroke="#303b4b" stroke-width="2"/>'

repos=json.loads(fetch(f'https://api.github.com/users/{user}/repos?per_page=100'))
langs=Counter(r['language'] for r in repos if r['language'] and not r['fork'] and r['name']!=user)
grid=fetch(f'https://github.com/users/{user}/contributions')
days={datetime.date.fromisoformat(k):int(v) for k,v in re.findall(r'data-date="([0-9-]+)"[^>]*data-level="(\d)"',grid)}
counts=re.findall(r'>([\d,]+) contributions? on ',grid)
assert len(days)>=350 and counts and langs
total=sum(int(x.replace(',','')) for x in counts)
print(total,langs,len(days))
body=box(880,146)
for i,(val,title) in enumerate([(f'{total:,}','Contributions'),(sum(v>0 for v in days.values()),'Active days')]):
    body+=text(26+i*178,81,val,36,'',700)+text(26+i*178,112,title,18,'muted')
body+=text(26,32,'PAST YEAR',15,'accent',700)+text(410,32,'PROJECTS BY LANGUAGE',15,'accent',700)
x=410
for i,(lang,num) in enumerate(langs.most_common(3)):
    color=['#59e5c4','#82aaff','#c39bff'][i]
    width=438*num/sum(langs.values())
    body+=f'<rect x="{x}" y="59" width="{max(1,width-4)}" height="13" rx="4" fill="{color}"/><circle cx="{417+i*145}" cy="105" r="6" fill="{color}"/>'
    body+=text(431+i*145,111,lang+'  '+str(num),18)
    x+=width
save('stats',880,146,body)

start=min(days)
cols=(max(days)-start).days//7+1
path=[(x,y) for x in range(cols) for y in (range(7) if x%2==0 else range(6,-1,-1))]
n=len(path)
body=''
for i,(x,y) in enumerate(path):
    level=days.get(start+datetime.timedelta(days=x*7+y),0)
    color=['#263142','#12594f','#15846e','#27b895','#59e5c4'][level]
    effect=''
    if level:
        effect=f'<animate begin="-3s" attributeName="fill" values="{color};#263142;{color};{color}" keyTimes="0;{(i+1.4)/(n+24):.6f};0.97;1" calcMode="discrete" dur="23s" repeatCount="indefinite"/>'
    body+=f'<rect x="{x*16+2}" y="{y*16+2}" width="12" height="12" rx="3" fill="{color}">{effect}</rect>'
route='M-14 8 '+' '.join(f'L{x*16+8} {y*16+8}' for x,y in path)+f' l30 0 h320'
body+=f'<defs><path id="route" d="{route}"/></defs>'
for j in reversed(range(9)):
    body+=f'<rect x="-7" y="-7" width="14" height="14" rx="4" fill="{["#fbfcff","#d5dfff","#afc3ff","#94adff","#809cff","#7287ee","#696fd3","#615eba","#554fa3"][j]}"><animateMotion begin="{j*.056-3}s" dur="23s" repeatCount="indefinite"><mpath xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="#route"/></animateMotion></rect>'
save('activity',cols*16,112,body)


# Keep the short summary and the expanded calendar in sync.
readme = root.parent / 'README.md'
active = sum(v > 0 for v in days.values())
summary = f'Over the past year, I made **{total:,} contributions** across **{active} active days**.'
updated, count = re.subn(r'(?<=<!-- stats:start -->).*?(?=<!-- stats:end -->)',
                         chr(10) + summary + chr(10), readme.read_text(encoding='utf8'), flags=re.S)
assert count == 1
readme.write_text(updated, encoding='utf8')
