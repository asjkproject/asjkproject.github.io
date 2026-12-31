"""Bharat ke rajpatra (egazette.gov.in) ke PDF text se zameen ke notice nikaalta hai. Zameen maalikon ke naam kabhi nahi rakhe jaate."""
import re
STATES='Andhra Pradesh|Arunachal Pradesh|Assam|Bihar|Chhattisgarh|Goa|Gujarat|Haryana|Himachal Pradesh|Jharkhand|Karnataka|Kerala|Madhya Pradesh|Maharashtra|Manipur|Meghalaya|Mizoram|Nagaland|Odisha|Punjab|Rajasthan|Sikkim|Tamil Nadu|Telangana|Tripura|Uttar Pradesh|Uttarakhand|West Bengal|Delhi|Jammu & Kashmir|Ladakh|Puducherry|Chandigarh|Andaman & Nicobar|Dadra & Nagar Haveli, Daman & Diu'.split('|')
key=lambda s:re.sub('[^a-z]','',s.lower().replace('&','and'))
SK={key(s):s for s in STATES};SK.update({'nctofdelhi':'Delhi','newdelhi':'Delhi','orissa':'Odisha','uttaranchal':'Uttarakhand','jammukashmir':'Jammu & Kashmir','utofjammuandkashmir':'Jammu & Kashmir','unionterritoryofjammuandkashmir':'Jammu & Kashmir','utofladakh':'Ladakh','chattisgarh':'Chhattisgarh','tamilnadu':'Tamil Nadu','pondicherry':'Puducherry'})
def state(s):
    k=key(re.sub(r'\(.*?\)','',s or ''))
    if k in SK:return SK[k]
    for a in sorted(SK,key=len,reverse=True):
        if a in k:return SK[a]
    return ''
def cap(s):
    s=re.sub(r'\s*\(\s*\d+\s*\)\s*$','',re.sub(r'\s+',' ',s or '')).strip(' .,:-')
    return ' '.join(w if re.search(r'\d',w) or (len(w)<4 and '.' in w) else w[:1].upper()+w[1:].lower() if w.isupper() or w.islower() else w for w in s.split(' '))
MON={m:i+1 for i,m in enumerate('JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER'.split())}
def pubdate(t):
    m=re.findall(r'Date:\s*(\d{4})\.(\d\d)\.(\d\d)',t)
    if m:return max('-'.join(x) for x in m)
    m=re.search(r'NEW\s+DELHI,?\s+\w+DAY,?\s+([A-Z]+)\s+(\d{1,2}),?\s+(\d{4})',t,re.I)
    if m and m[1].upper() in MON:return '%s-%02d-%02d'%(m[3],MON[m[1].upper()],int(m[2]))
    return ''
NAT=[(1,r'road|rasta|marg|chak\s?m|sadak|path\b|highway|street|sarak|pwd|kharanja|cart track|raasta|vazhi'),(5,r'canal|nala|nali|nalla|talab|river|water|pond|nadi|tank|well|nehar|nahar|drain|pokhar|johad|khal|streem|stream|ditch|kulam|vagu|jal'),(6,r'forest|jungle|\bvan\b|reserve'),(7,r'commerc|shop|industr'),(2,r'resid|abadi|aabadi|house|homestead|gharbari|building|bastu|vastu|habitation|makan|purayidam'),(8,r'graz|gochar|gauchar|charagah|charnoi|pasture|gairan'),(3,r'non[\s-]*agri|converted|\bna\b|n\.a'),(9,r'garden|orchard|bagh|plantation|bagayat|horti'),(4,r'barren|banjar|waste|parti|parat|usar|gair\s*mum|padtar|poramboke|kharab|fallow|padit|unuse|un-?cultiv'),(11,r'irrigat|\bwet|nanja|sinchit|nahri|double crop'),(10,r'\bdry|punja|unirrig|barani|asinchit|single crop'),(0,r'agri|farm|krishi|cultiv|khet|crop|kheti|paddy|jirayat|sali|danga|raiyat|chahi|bhumidhar|matak')]
def nat(s):
    s=s.lower()
    if re.search(r'non[\s-]*agri',s):return 3
    if s.startswith('agri'):return 0
    for c,r in NAT:
        if re.search(r,s):return c
    return ''
OWN=[('C',r'common|shared|shamilat|joint|private\s*[/&,]\s*gov|gov\w*\s*[/&,]\s*private'),('P',r'private|patta|raiyati|raiyat'),('G',r'gov\w*\.?|govt|public|forest|panchayat|sarkari|gram sabha|temple|trust|railway')]
ROW=re.compile(r'^\s*(?:(\d{1,5})\s+)?(\S.*?)??\s*\b(Private|Government|Govt\.?|Goverment|Common|Forest|Public|Gram Sabha|Panchayat|Patta|Raiyati|Sarkari)\b\s*(.*)$',re.I)
NUM=r'(?<![\w./-])(\d{1,5}(?:\.\d+)?|\.\d+)(?![\w/-])'
HEAD=re.compile(r'GAZETTE OF INDIA|^\s*\[?PART II|भाग|रािपत्र|राजपत्र|Sl\.?\s*No|Survey|^\s*\d(\s+\d){3,}\s*$|Hectares\)|Local Unit')
def road(t):
    """MoRTH: 3A / 3D"""
    i=[m.start() for m in re.finditer(r'MINISTRY OF ROAD\s+TRANSPORT',t)]
    if not i:return None
    e=t[i[0]:];b=re.search(r'^\s*(?:THE\s+)?SCHEDULE\b',e,re.M)
    pre=re.sub(r'\s+',' ',e[:b.start()] if b else e[:9000])
    if re.search(r'section 3\s?\(?D\)?|3D\s*\(1\)',pre) and re.search(r'shall vest|should be acquired|be acquired for the aforesaid',pre):k='3D'
    elif re.search(r'intention to acquire|objections? to the use of such land|object to the use of such land',pre) and re.search(r'section 3\s?\(?A|3A\b',pre):k='3A'
    else:return None
    body=e[b.start():] if b else e
    m=re.search(r'\bN\.?\s?H\.?[\s\-–]*(?:No\.?\s*)?(\d{1,4}\s?[A-Z]{0,3})\b',pre+' '+re.sub(r'\s+',' ',body[:900]));nh='NH-'+m[1].replace(' ','') if m else ''
    if not nh:
        m=re.search(r'\b(?:N\.?E\.?[\s-]?|National Expressway\s*(?:No\.?)?\s*)(\d{1,2}[A-Z]?)\b',pre);nh='NE-'+m[1] if m else ''
    if not nh:
        m=re.search(r'National Highway\s*(?:No\.?|Number)?\s*[-–]?\s*(\d{1,4}[A-Z]{0,2})\b',pre+' '+re.sub(r'\s+',' ',body[:900]));nh='NH-'+m[1] if m else ''
    nh=re.sub(r'(IN|IS|OF|ON|TO|AND|THE|AT|BY)$','',nh)
    m=re.search(r'\bkm\.?\s*([\d.+]+)\s*(?:\([^)]*\)\s*)?(?:to|and|-)\s*(?:km\.?)?\s*([\d.+]+)',pre,re.I);km='Km. %s to Km. %s'%(m[1].rstrip('.').replace('+','.'),m[2].rstrip('.').replace('+','.')) if m else ''
    if not nh:
        m=re.search(r'(?:operation of|for|namely)\s+((?:[A-Z][\w\-–/]*\s+){1,9}(?:Expressway|Ring Road|Bypass|Highway|Corridor)(?:\s+(?:from\s+)?[A-Z][\w-]+(?:\s*(?:to|-|–)\s*[A-Z][\w-]+)?)?)',pre)
        if m and len(m[1])<90 and not re.match(r'National High',m[1]):nh=re.sub(r'\s+',' ',m[1]).strip()
    m=re.search(r'Competent Authority,?\s*(?:namely|viz)\.?,?:?\s*(.{4,140}?)\s+in writing',pre,re.I);off=m[1].strip(' ,') if m else ''
    m=re.search(r'State\s*:?-?\s*([A-Za-z &]+?)(?:\s{2,}|\(|,|$)',body,re.M);st=state(m[1]) if m else ''
    if not st:
        m=re.search(r'state of\s+([A-Za-z\-& ]{3,30})',pre+' '+re.sub(r'\s+',' ',body[:900]),re.I);st=state(m[1]) if m else ''
    if not st:return None
    m=re.search(r'district (?:of\s+)?([A-Z][A-Za-z.\-& ]{2,30}?)\s*(?:,|in the|\()',pre,re.I);dis=cap(m[1]) if m else ''
    V=[];cur=None;teh='';lines=body.split('\n');seen=set()
    for n,l in enumerate(lines):
        if re.search(r'\[F\.?\s*No|\[फा',l):break
        x=l.strip()
        if not x:continue
        m=re.search(r'\bDistrict\s*:?-?\s*([A-Za-z.\-&, ]+?)\s*(?:\(|$|\s{3,})',l)
        if m and (re.search(r'\bState\b',l) or re.match(r'District\b',x)) and ':' in l:dis=cap(m[1]);continue
        m=re.match(r'(?:Taluka?|Tehsil|Taluq|Mandal|Block|Sub[- ]?Division|Circle|Tahsil|Anchal|Subdistrict|R\.?D\.? Block)\s*(?:Name)?\s*[:\-–]\s*(.+)$',x,re.I)
        if m:teh=cap(re.split(r'\s{3,}|Village',m[1])[0]);
        m=re.search(r'\b(?:Village|Mouza|Mauza|Gram)\s*(?:Name)?\s*[:\-–]\s*(.+)$',x,re.I)
        if m:
            nm=cap(re.split(r'\s{3,}',m[1])[0])
            if nm and len(nm)<70:
                cur=next((v for v in V if v[2]==nm and v[1]==teh and v[0]==dis),None)
                if not cur:cur=[dis,teh,nm,[]];V.append(cur)
            continue
        if HEAD.search(l) or not cur or re.match(r'Total',x):continue
        m=ROW.match(l)
        if not m or not (m[2] or m[1]):continue
        rest=m[4];pl=(m[2] or '').strip()
        if not pl:pl=m[1]
        pl=re.sub(r'\s+',' ',pl).strip(' .,')
        if (not re.search(r'\d',pl) and not m[1]) or len(pl)>40:continue
        if k=='3A':
            r=re.search(NUM+r'\s*$',rest)
            if not r:
                q=re.findall(NUM,rest);r=None;a=float(q[-1]) if q else None
            else:a=float(r[1])
            na=re.split(NUM,rest)[0]
        else:
            r=re.search(NUM,rest);a=float(r[1]) if r else None;na=rest[:r.start()] if r else rest
        if a is None:
            # rakba agli line me (lambi 'nature' ki wajah se)
            continue
        if a>2000:continue
        o=next((c for c,z in OWN if re.match(z,m[3]+' '+rest.strip()[:14],re.I)),'P')
        kk=(cur[2],pl,a)
        if kk in seen:continue
        seen.add(kk);cur[3].append([pl[:28],round(a,5),o,nat(na.strip())])
    A=[p[1] for v in V for p in v[3]]
    if A and (max(A)>400 or sum(A)/len(A)>15):
        for v in V:v[3]=[]   # ikai hectare nahi hai (jaise kanal-marla), galat number na dikhe
    return dict(k=k,st=st,nh=nh,km=km,off=off[:90],v=V)
def rail(t):
    i=[m.start() for m in re.finditer(r'MINISTRY OF RAILWAYS',t)]
    if not i:return None
    e=t[i[0]:];b=re.search(r'^\s*(?:THE\s+)?SCHEDULE\b',e,re.M);pre=re.sub(r'\s+',' ',e[:b.start()] if b else e[:7000])
    if re.search(r'20\s?E',pre) and re.search(r'shall be acquired|should be acquired|shall vest',pre):k='20E'
    elif re.search(r'20\s?A',pre) and re.search(r'inten\w+ to acquire|required for',pre):k='20A'
    else:return None
    m=re.search(r'(?:Special Railway Project|project),?\s*(?:namely|viz|for|i\.e\.)[\s,:\-–"“]*(.{8,190}?)(?:["”]|\s+in the (?:State|District)|,? hereby|, in (?:the )?district|\. )',pre,re.I)
    nm=re.sub(r'\s+',' ',m[1]).strip(' ,.;:"“”') if m else ''
    if not nm:return None
    if re.search(r'GAZETTE',nm):nm=re.sub(r'\d*\s*THE GAZETTE OF INDIA.*?\]\s*','',nm).strip()
    m=re.search(r'state of\s+([A-Za-z\-& ]{3,30})',pre,re.I);st=state(m[1]) if m else ''
    m=re.search(r'district (?:of\s+)?([A-Z][A-Za-z.\-& ]{2,28}?)(?:\s+(?:in|of|under|and)\b|,|\.)',pre);dis=cap(m[1]) if m else ''
    v=[];body=e[b.start():] if b else ''
    for m in re.finditer(r'(?:Village|Mouza)\s*(?:Name)?\s*[:\-–]\s*([A-Za-z][A-Za-z .()\-]{2,40}?)(?=\s{2,}|$)',body,re.M):
        n=cap(m[1])
        if n not in v:v.append(n)
    return dict(k=k,name=nm[:180],v=v[:40],st=st,d=dis)
