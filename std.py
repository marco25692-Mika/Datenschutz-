import json,subprocess,urllib.request as u
t=subprocess.check_output('gcloud auth print-access-token',shell=True).decode().strip()
H={'Authorization':'Bearer '+t,'x-goog-user-project':'ja-wort-hochzeitsplaner'}
P='https://firestore.googleapis.com/v1/projects/ja-wort-hochzeitsplaner/databases/(default)/documents/'
def lst(path):
    r=[];n=''
    while True:
        d=json.load(u.urlopen(u.Request(P+path+'?pageSize=300'+('&pageToken='+n if n else ''),headers=H)));r+=d.get('documents',[]);n=d.get('nextPageToken')
        if not n: return r
W=lst('weddings');gesendet=beantwortet=zugesagt=gaeste=0;hoch=0
for w in W:
    g=lst(w['name'].split('/documents/')[1]+'/guests');gaeste+=len(g)
    s=[x for x in g if x['fields'].get('invitedAt',{}).get('timestampValue')]
    gesendet+=len(s);hoch+=1 if s else 0
    beantwortet+=sum(1 for x in g if x['fields'].get('answeredAt',{}).get('timestampValue'))
    zugesagt+=sum(1 for x in s if x['fields'].get('rsvp',{}).get('stringValue')=='zugesagt')
print('SAVE-THE-DATES')
print('Hochzeiten gesamt:        ',len(W))
print('Gaeste gesamt:            ',gaeste)
print('Karten verschickt:        ',gesendet)
print('Hochzeiten mit Versand:   ',hoch)
print('Antworten eingegangen:    ',beantwortet)
print('davon zugesagt (versch.): ',zugesagt)
