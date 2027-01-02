# Wachstum pro Tag (letzte 30 Tage): Konten, Hochzeiten, Käufe, Besuche – kompakt
import json,subprocess,urllib.request as u,datetime,collections
t=subprocess.check_output('gcloud auth print-access-token',shell=True).decode().strip()
H={'Authorization':'Bearer '+t,'x-goog-user-project':'ja-wort-hochzeitsplaner'}
P='https://firestore.googleapis.com/v1/projects/ja-wort-hochzeitsplaner/databases/(default)/documents/'
def get(url): return json.load(u.urlopen(u.Request(url,headers=H)))
def lst(path):
    r=[];n=''
    while True:
        d=get(P+path+'?pageSize=300'+('&pageToken='+n if n else ''));r+=d.get('documents',[]);n=d.get('nextPageToken')
        if not n: return r
acc=collections.Counter();n=''
while True:
    d=get('https://identitytoolkit.googleapis.com/v1/projects/ja-wort-hochzeitsplaner/accounts:batchGet?maxResults=500'+('&nextPageToken='+n if n else ''))
    for a in d.get('users',[]): acc[datetime.datetime.fromtimestamp(int(a.get('createdAt','0'))/1000).strftime('%Y-%m-%d')]+=1
    n=d.get('nextPageToken')
    if not n: break
wed=collections.Counter();prem=collections.Counter();aktiv=0
for w in lst('weddings'):
    f=w['fields'];c=next(iter(f.get('createdAt',{}).values()),'')[:10];wed[c]+=1
    if f.get('premium',{}).get('mapValue',{}).get('fields'): prem[c]+=1
vis={x['name'].split('/')[-1]:{k:int(next(iter(v.values()))) for k,v in x.get('fields',{}).items() if 'integerValue' in v} for x in lst('visits')}
print('Tag         Konten Hochz. Prem. KaufW KaufI  Aufrufe  Top-Felder')
today=datetime.date.today()
for i in range(30,-1,-1):
    d=(today-datetime.timedelta(days=i)).isoformat();v=vis.get(d,{})
    pv=sum(x for k,x in v.items() if k.startswith(('seite','page','aufruf','besuch','view')))
    top=sorted(((x,k) for k,x in v.items()),reverse=True)[:3]
    print(f"{d} {acc[d]:6} {wed[d]:6} {prem[d]:5} {v.get('kaeufe_web',0):5} {v.get('kaeufe_ios',0):5} {pv:8}  "+' '.join(f'{k}={x}' for x,k in top))
print('GESAMT Konten',sum(acc.values()),'Hochzeiten',sum(wed.values()),'mit Premium',sum(prem.values()))
print('FERTIG_GROW')
