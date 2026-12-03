from collaboration import *
from datetime import timedelta
with db() as c:
 c.executescript('''CREATE TABLE IF NOT EXISTS agreements_log(id INTEGER PRIMARY KEY,customer INTEGER NOT NULL REFERENCES customers(id),actor TEXT NOT NULL,stage TEXT NOT NULL,body TEXT NOT NULL,contact TEXT NOT NULL,effective TEXT,previous INTEGER UNIQUE REFERENCES agreements_log(id),created TEXT DEFAULT CURRENT_TIMESTAMP);''')

def sales_only(u):
 if u['team'] not in ('영업','본부장'): raise HTTPException(403)

@app.get('/workspace/alert-count')
def alert_count(r:Request):
 with db() as c:
  u=user(r,c)
  n=sum(1 for a in c.execute('SELECT comm_alerts.*,comm.customer,comm.sender,comm.recipient,comm.kind FROM comm_alerts JOIN comm ON comm.id=comm_alerts.request WHERE uid=? AND seen=0',(u['id'],)) if allowed(c,u,a))
  from changes import share_unread, schedule_pending
  n+=share_unread(c,u)
  h=sum(1 for x in c.execute('SELECT handoffs.*,tracking.customer FROM handoffs JOIN tracking ON tracking.id=handoffs.tracking WHERE ack IS NULL') if u['id']=='qualitylead' or u['team']=='본부장' or (u['team']=='영업' and x['customer'] in {a['id'] for a in companies(c,u)}))
  return Response(__import__('json').dumps({'unread':n,'pending_handoffs':h,'pending_changes':schedule_pending(c,u)}),media_type='application/json',headers={'Cache-Control':'no-store'})

@app.get('/workspace/agreements')
def agreements(r:Request,customer:int=0):
 with db() as c:
  u=user(r,c); sales_only(u); b=''
  if customer: scope(c,u,customer)
  for a in companies(c,u):
   if customer and a['id']!=customer: continue
   cid=a['id']; b+=f'<section><h2>{esc(a["name"])}</h2><form method="post">{hidden(u)}<input type="hidden" name="customer" value="{cid}"><input type="hidden" name="return_customer" value="{1 if customer else 0}"><label>협의 내용</label><textarea name="body" required></textarea><label>고객 담당자</label><input name="contact" required><button>요청 등록</button></form>'
   for x in c.execute('SELECT * FROM agreements_log WHERE customer=? ORDER BY id DESC',(cid,)):
    b+=f'<p>#{x["id"]} · {esc(x["stage"])} · {esc(x["created"])} · {esc(x["actor"])} · {esc(x["contact"])} · 적용일 {esc(x["effective"])} · 이전 기록 {esc(x["previous"])}</p><p>{esc(x["body"])}</p>'
    if x['stage']!='적용' and not c.execute('SELECT 1 FROM agreements_log WHERE previous=?',(x['id'],)).fetchone():
     b+=f'<form method="post">{hidden(u)}<input type="hidden" name="customer" value="{cid}"><input type="hidden" name="return_customer" value="{1 if customer else 0}"><input type="hidden" name="previous" value="{x["id"]}"><label>확인 근거 및 내용</label><textarea name="body" required></textarea><label>확인 담당자</label><input name="contact" required><label>적용일</label><input type="date" name="effective" required><button>{"확정" if x["stage"]=="요청" else "적용"} 기록</button></form>'
   b+='</section>'
  return render(u,'고객 협의 이력',b)
@app.post('/workspace/agreements')
async def agreement_save(r:Request):
 f=await form(r)
 with db() as c:
  u=user(r,c); sales_only(u); csrf(u,f); cid=integer(f.get('customer')); scope(c,u,cid); c.execute('BEGIN IMMEDIATE'); body=f.get('body','').strip(); contact=f.get('contact','').strip(); prev=f.get('previous'); effective=f.get('effective',''); stage='요청'
  if not body or len(body)>5000 or not contact or len(contact)>200: raise HTTPException(400)
  if prev:
   x=c.execute('SELECT * FROM agreements_log WHERE id=? AND customer=?',(integer(prev),cid)).fetchone()
   if not x or x['stage']=='적용' or c.execute('SELECT 1 FROM agreements_log WHERE previous=?',(x['id'],)).fetchone(): raise HTTPException(409)
   stage='확정' if x['stage']=='요청' else '적용'
   try: d=date.fromisoformat(effective)
   except ValueError: raise HTTPException(400)
   if stage=='적용' and d>date.today(): raise HTTPException(400)
  else: effective=''
  c.execute('INSERT INTO agreements_log(customer,actor,stage,body,contact,effective,previous) VALUES(?,?,?,?,?,?,?)',(cid,u['id'],stage,body,contact,effective,prev or None))
 return redirect(f'/workspace/agreements?customer={cid}' if f.get('return_customer')=='1' else '/workspace/agreements')

@app.get('/workspace/weekly')
def weekly_workspace(r:Request,start:str='',end:str=''):
 with db() as c:
  u=user(r,c); sales_only(u); today=date.today(); start=start or (today-timedelta(days=7)).isoformat(); end=end or today.isoformat()
  try: a,b=date.fromisoformat(start),date.fromisoformat(end)
  except ValueError: raise HTTPException(400)
  if a>b or (b-a).days>366: raise HTTPException(400)
  ids={x['id'] for x in companies(c,u)}; lines=[f'업무보고 {start} ~ {end}','기간 내 기록 (UTC 저장일 기준)']
  for table,sql in [('영업 변경','SELECT tracking.customer,tracking_audit.created,tracking_audit.actor,tracking.code AS body FROM tracking_audit JOIN tracking ON tracking.id=tracking_audit.tracking'),('협업 소통','SELECT comm.customer,comm_events.created,comm_events.actor,comm.title || ": " || comm_events.action AS body FROM comm_events JOIN comm ON comm.id=comm_events.request'),('고객 협의','SELECT customer,created,actor,stage || ": " || body AS body FROM agreements_log'),('신규 협업','SELECT customer,created,sender AS actor,title AS body FROM comm')]:
   lines.append('['+table+']')
   for x in c.execute(sql):
    if x['customer'] in ids and start<=x['created'][:10]<=end: lines.append(f'{x["created"][:10]} · {x["actor"]} · {x["body"]}')
  lines.append('[현재 미종결 협업 — 기간 말 상태 아님]')
  for x in c.execute("SELECT * FROM comm WHERE state!='종결'"):
   if x['customer'] in ids: lines.append(f'{x["title"]} · {x["state"]} · {x["due"] or "기한 미지정"}')
  return render(u,'주간 업무보고',f'<section><form><input type="date" name="start" value="{start}"><input type="date" name="end" value="{end}"><button>조회</button></form><textarea readonly rows="24">{esc(chr(10).join(lines))}</textarea></section>')
