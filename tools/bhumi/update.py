#!/usr/bin/env python3
"""Bhumi Nazar: roz naye rajpatra dekho, zameen ke notice app ke data me jodo.
Chalana: python3 update.py <data folder> [pdf text wala test folder]"""
import json,os,re,subprocess,sys,time,datetime,urllib.request,urllib.error
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parse import road,rail,pubdate,key
OUT=sys.argv[1];TEST=sys.argv[2] if len(sys.argv)>2 else ''
IST=datetime.timezone(datetime.timedelta(hours=5,minutes=30));NOW=datetime.datetime.now(IST);TODAY=NOW.strftime('%Y-%m-%d')
KEEP=270;GAP=60;MAXNEW=700
B='https://egazette.gov.in/WriteReadData/%d/%d.pdf'
p=lambda f:os.path.join(OUT,f)
def rd(f,d=None):
    try:return json.load(open(p(f),encoding='utf8'))
    except FileNotFoundError:return d
def wr(f,o):
    os.makedirs(os.path.dirname(p(f)),exist_ok=True);t=p(f)+'.tmp'
    json.dump(o,open(t,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));os.replace(t,p(f))
slug=lambda s:re.sub('^-|-$','',re.sub('[^a-z]+','-',s.lower()))
class Down(Exception):pass
def get(i):
    """PDF ka text, saal. Nahi mila to None."""
    if TEST:
        f=f'{TEST}/{i}.txt';return (open(f,errors='ignore').read(),2026) if os.path.exists(f) else None
    for y in ([NOW.year,NOW.year-1] if NOW.month<3 else [NOW.year]):
        for n in range(3):
            try:
                r=urllib.request.Request(B%(y,i),headers={'User-Agent':'Mozilla/5.0 (BhumiNazar data)'})
                with urllib.request.urlopen(r,timeout=90) as h:
                    d=h.read(150_000_000)
                if d[:4]!=b'%PDF':break
                open('/tmp/g.pdf','wb').write(d)
                t=subprocess.run(['pdftotext','-layout','/tmp/g.pdf','-'],capture_output=True,timeout=300).stdout.decode('utf8','ignore')
                return t,y
            except urllib.error.HTTPError as e:
                if e.code in (404,410):break
                time.sleep(5*(n+1))
            except subprocess.TimeoutExpired:return '',y
            except Exception as e:
                if n==2:raise Down(f'{i}: {e}')
                time.sleep(8*(n+1))
    return None
idx=rd('idx.json');S=rd('state.json');by={s:rd('n_'+slug(s)+'.json',[]) for s in idx['st']}
base=len(idx['V'])
M=[[n,[e[1:] for e in by.get(n[3],[]) if e[0]==k],n[3]] for k,n in enumerate(idx['N'])] # notice + uske gaon
have={m[0][0] for m in M}|{r[0] for r in idx['L']}
dist={}
for n,_,s in M:
    for d in n[11]:dist.setdefault((s,key(d)),d)
last=S['last'];wait=set(S.get('wait',[]));new=0;look=0;tail=0;top=last;err='';fresh=[]
def add(i):
    global new,look,top
    g=get(i)
    if not g:return False
    look+=1;t,y=g;top=max(top,i);wait.discard(i)
    if i in have:return True
    d=pubdate(t) or TODAY
    if d>TODAY:d=TODAY
    if d[:4]!=str(y):d=f'{y}-12-31' if d[:4]>str(y) else f'{y}-01-01'
    r=road(t)
    if r:
        v=[];A=[]
        for a,te,vi,pl in r['v']:
            a=dist.setdefault((r['st'],key(a)),a) if a else ''
            v.append([a,te,vi,pl]);A+=[] if a in A or not a else [a]
        n=sum(len(x[3]) for x in v);ha=round(sum(q[1] for x in v for q in x[3]),3)
        if not v:return True
        M.append([[i,r['k'],d,r['st'],r['nh'],r['km'],r['off'],len(v),n,ha,1 if n else 0,A],v,r['st']]);new+=1;fresh.append(('ROAD',i,r['st'],r['nh'],len(v),n))
    else:
        l=rail(t)
        if l:idx['L'].append([i,d,l['name'],l['k'],l['v'],l['st'],l['d']]);new+=1;fresh.append(('RAIL',i,l['name'][:50]))
    return True
try:
    for i in sorted(wait):add(i)
    i=last
    while tail<GAP and look<MAXNEW:
        i+=1
        if add(i):tail=0
        else:tail+=1;wait.add(i)
except Down as e:err=str(e)
wait={i for i in wait if top-400<i<top}
old=(NOW-datetime.timedelta(days=KEEP)).strftime('%Y-%m-%d')
M=[m for m in M if m[0][2]>=old];M.sort(key=lambda m:(m[0][2],m[0][0]),reverse=True)
idx['L']=sorted([r for r in idx['L'] if r[1]>=old],key=lambda r:(r[1],r[0]),reverse=True)
N=[m[0] for m in M];st={};V=[];seen=set();nn={}
for k,(n,v,s) in enumerate(M):
    a=st.setdefault(s,[0,0,0]);a[0]+=1
    for e in v:
        nn.setdefault(s,[]).append([k]+e);a[2]+=len(e[3])
        q=(e[2],e[0],s)
        if q not in seen:seen.add(q);V.append(list(q));a[1]+=1
if len(V)<base*.8:sys.exit(f'Ruk gaya: gaon {base} se {len(V)} ho gaye, kuch galat hai')
S.update(last=top,wait=sorted(wait),ran=NOW.isoformat(timespec='minutes'))
print(f'dekhe {look} gazette, naye notice {new}, aakhri id {top}, baaki {len(wait)}',err)
for x in fresh:print(' ',*x)
if look or not err:
    idx.update(N=N,st=st,V=V,upd=TODAY)
    wr('idx.json',idx)
    for s in nn:wr('n_'+slug(s)+'.json',nn[s])
    lim=(NOW-datetime.timedelta(days=12)).strftime('%Y-%m-%d')
    wr('../latest.json',[[str(n[0]),s,e[0],e[2]] for n,v,s in M if n[2]>=lim for e in v]+[[str(r[0]),r[5],r[6],g] for r in idx['L'] if r[1]>=lim and r[5] for g in r[4]])
wr('state.json',S)
if err and not look:sys.exit('egazette nahi khula: '+err)
