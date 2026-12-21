import json,subprocess,urllib.request as u
t=subprocess.check_output('gcloud auth print-access-token',shell=True).decode().strip()
H={'Authorization':'Bearer '+t,'x-goog-user-project':'ja-wort-hochzeitsplaner'}
P='https://firestore.googleapis.com/v1/projects/ja-wort-hochzeitsplaner/databases/(default)/documents/'
def get(url):
    return json.load(u.urlopen(u.Request(url,headers=H)))
def lst(path):
    r=[];n=''
    while True:
        d=get(P+path+'?pageSize=300'+('&pageToken='+n if n else ''));r+=d.get('documents',[]);n=d.get('nextPageToken')
        if not n: return r
def v(f,k):
    x=f.get(k,{});return next(iter(x.values()),'') if x else ''
# auth users
users={};n=''
while True:
    d=get('https://identitytoolkit.googleapis.com/v1/projects/ja-wort-hochzeitsplaner/accounts:batchGet?maxResults=500'+('&nextPageToken='+n if n else ''))
    for a in d.get('users',[]):
        users[a['localId']]=a
    n=d.get('nextPageToken')
    if not n: break
def who(uid):
    a=users.get(uid);
    if not a: return '?'
    e=a.get('email','') or '-';prov=','.join(p['providerId'].split('.')[0] for p in a.get('providerUserInfo',[])) or 'password'
    return e[:4]+'…('+prov+')'
inwed=set()
rows=[]
for w in lst('weddings'):
    f=w['fields'];wid=w['name'].split('/')[-1]
    c=v(f,'createdAt')[:16]
    roles=f.get('roles',{}).get('mapValue',{}).get('fields',{})
    inwed|=set(roles.keys())
    g=lst('weddings/'+wid+'/guests');tb=lst('weddings/'+wid+'/tables');ts=lst('weddings/'+wid+'/tasks');bu=lst('weddings/'+wid+'/budget')
    yes=sum(1 for x in g if v(x['fields'],'rsvp')=='zugesagt');sent=sum(1 for x in g if x['fields'].get('invitedAt',{}).get('timestampValue'))
    done=sum(1 for x in ts if v(x['fields'],'isDone') is True)
    prem=list(f.get('premium',{}).get('mapValue',{}).get('fields',{}).keys())
    owner=[k for k,r in roles.items() if v({'r':r},'r')=='owner']
    rows.append((c,len(g),yes,sent,len(tb),done,len(ts),len(bu),len(roles),','.join(prem) or '-',who(owner[0]) if owner else '?',bool(v(f,'date')),v(f,'ref') or ''))
print('erstellt          Gäste zug. verschickt Tische Aufg.erl. Budget Team Premium   Datum Besitzer      Quelle')
for r in sorted(rows):
    print(f'{r[0]:16} {r[1]:5} {r[2]:4} {r[3]:5} {r[4]:6} {r[5]:3}/{r[6]:<3} {r[7]:6} {r[8]:4} {r[9]:9} {"ja" if r[11] else "-":5} {r[10]:12} {r[12]}')
print('\nKonten ohne Hochzeit:')
for uid,a in sorted(users.items(),key=lambda x:x[1].get('createdAt','')):
    if uid not in inwed:
        import datetime
        print(datetime.datetime.fromtimestamp(int(a.get('createdAt','0'))/1000).strftime('%d.%m %H:%M'),uid[:6],who(uid),'verifiziert' if a.get('emailVerified') else 'unverif.')
