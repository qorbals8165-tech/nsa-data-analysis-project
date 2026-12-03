from multiuser import *
from urllib.parse import quote
with db() as c:
 c.executescript('''CREATE TABLE IF NOT EXISTS comm(id INTEGER PRIMARY KEY,customer INTEGER REFERENCES customers(id),tracking INTEGER REFERENCES tracking(id),sender TEXT REFERENCES users(id),recipient TEXT REFERENCES users(id),kind TEXT,title TEXT,body TEXT,state TEXT DEFAULT '미확인',due TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS comm_events(id INTEGER PRIMARY KEY,request INTEGER REFERENCES comm(id),actor TEXT,action TEXT,body TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS comm_files(id INTEGER PRIMARY KEY,request INTEGER REFERENCES comm(id),name TEXT,data BLOB,actor TEXT); CREATE TABLE IF NOT EXISTS comm_alerts(id INTEGER PRIMARY KEY,request INTEGER REFERENCES comm(id),uid TEXT,body TEXT,seen INTEGER DEFAULT 0,created TEXT DEFAULT CURRENT_TIMESTAMP);''')
with db() as c:
 c.execute("CREATE TABLE IF NOT EXISTS comm_receipts(request INTEGER,uid TEXT,state TEXT DEFAULT '미확인',PRIMARY KEY(request,uid))")
 c.execute("INSERT OR IGNORE INTO comm_receipts(request,uid,state) SELECT id,recipient,CASE WHEN kind='공동 협업' AND state!='종결' THEN '미확인' ELSE state END FROM comm")
 c.execute("INSERT OR IGNORE INTO comm_receipts(request,uid,state) SELECT id,'qc',CASE WHEN state='종결' THEN '결과 전달' ELSE '미확인' END FROM comm WHERE kind='공동 협업'")

TARGETS={'기술문의':'research','제품 개선':'research','품질문의':'qc','공동 협업':'research','기타 협의':'director'}
def allowed(c,u,x):
 if u['team']=='본부장': return True
 if u['team']=='영업': return bool(c.execute('SELECT 1 FROM customer_owners WHERE customer=? AND uid=?',(x['customer'],u['id'])).fetchone())
 return u['id'] in (x['sender'],x['recipient']) or (x['kind']=='공동 협업' and u['id']=='qc')
def item(c,u,i):
 x=c.execute('SELECT comm.*,customers.name FROM comm JOIN customers ON customers.id=comm.customer WHERE comm.id=?',(i,)).fetchone()
 if not x or not allowed(c,u,x): raise HTTPException(404)
 return x
def alert(c,i,uid,body): c.execute('INSERT INTO comm_alerts(request,uid,body) VALUES(?,?,?)',(i,uid,body))
def participants(x): return {x['sender'],x['recipient']} | ({'qc'} if x['kind']=='공동 협업' else set())
def render(u,title,body):
 import re
 from visual092 import icon, NAV_ICONS
 sales=u['team'] in ('영업','본부장')
 groups=[('제품 및 변경사항',[('/workspace/home','홈'),('/workspace/catalog','제품 정보'),('/workspace/conditions','업체별 공급조건')] if sales else [('/workspace/home','홈'),('/workspace/catalog','제품 정보')]),('변경 관리',[('/workspace/changes','제품·공급조건 변경'),('/workspace/change-sharing','변경 공유·확인'),('/workspace/change-schedule','변경 적용 일정')]),('업체 관리',[('/workspace/customers','담당 업체'),('/workspace/notes','업체 특이사항'),('/workspace/agreements','고객 협의 이력')] if sales else []),('부서 간 소통',[('/workspace/comm','전체 요청'),('/workspace/comm?box=in','받은 요청'),('/workspace/comm?box=out','보낸 요청'),('/workspace/alerts','알림센터')]+([('/workspace/comm/new','협업 요청 작성')] if sales else [])),('업무 참고',([('/workspace','ERP 진행 참고'),('/workspace/weekly','주간 업무보고')] if sales else [])+([('/workspace/inbox','품질지원 발주함')] if u['team'] in ('영업','본부장','품질지원') else [])),('관리자',[('/workspace/director','본부장 통합 현황'),('/workspace/owners','담당 배정')] if u['team']=='본부장' else [])]
 navigation=[]
 for i,(label,links) in enumerate(groups):
  if not links: continue
  items=''.join(f'<a href="{path}">{icon(NAV_ICONS[path]) if path in NAV_ICONS else ""}{name}</a>' for path,name in links)
  if i<2:
   navigation.append(f'<div class="nav-core"><div class="nav-group">{label}</div>{items}</div>')
  else:
   navigation.append(f'<details class="nav-fold"><summary class="nav-group">{label}</summary>{items}</details>')
 h=('<header class="work-nav"><div class="nav-brand"><span class="brand-mark" aria-hidden="true">N</span>'
    '<div><b>NSA WORKS</b><small class="nav-version">v0.9.3 · 제품 정보 지원</small></div></div>'
    '<nav aria-label="업무 메뉴">'+''.join(navigation)+'</nav>'
    +f'<div class="nav-account"><p>{esc(u["id"])} · {esc(u["team"])}</p><form method="post" action="/logout">{hidden(u)}<button>로그아웃</button></form></div></header>')
 h += '<script>async function pollNSA(){try{const r=await fetch("/workspace/alert-count",{cache:"no-store"});if(!r.ok)return;const d=await r.json();document.getElementById("nsa-count").textContent="미확인 알림 "+d.unread+" · 미접수 발주 "+d.pending_handoffs+" · 적용 일정 "+d.pending_changes;}catch(e){}} document.addEventListener("DOMContentLoaded",()=>{pollNSA();setInterval(pollNSA,15000)});</script>'
 h=h.replace('</header>','<p id="nsa-count" aria-live="polite"></p></header>')
 return HTMLResponse(re.sub(r'<header>.*?</header>',lambda _:h,raw_page(title,body).body.decode(),flags=re.S),headers={'Cache-Control':'no-store'})
@app.get('/workspace/home')
def hub(r:Request):
 with db() as c:
  u=user(r,c); rows=[x for x in c.execute('SELECT * FROM comm') if allowed(c,u,x)]; unread=sum(1 for a in c.execute('SELECT * FROM comm_alerts WHERE uid=? AND seen=0',(u['id'],)) if any(x['id']==a['request'] for x in rows)); pending=sum(x['state']!='종결' for x in rows); handoffs=sum(1 for x in c.execute('SELECT handoffs.*,tracking.customer FROM handoffs JOIN tracking ON tracking.id=handoffs.tracking WHERE ack IS NULL') if u['team'] in ('품질지원','본부장') or (u['team']=='영업' and any(a['id']==x['customer'] for a in companies(c,u))))
  primary=('제품 정보 검색','/workspace/catalog','제품명, Cat.No., 약칭으로 조회')
  actions=[primary,('변경 공유 확인','/workspace/change-sharing','받은 변경사항과 읽음 상태 확인'),('변경 적용 일정','/workspace/change-schedule','적용 예정과 후속 확인 조회')]
  if u['team'] in ('영업','본부장'):
   actions.insert(1,('업체별 공급조건','/workspace/conditions','담당 업체의 제품별 조건 조회'))
  from visual092 import icon, NAV_ICONS
  quick='<section class="home-quick"><h2>바로가기</h2><div class="quick-grid">'+''.join(
   f'<a class="quick-card" href="{path}"><span class="quick-symbol">{icon(NAV_ICONS[path])}</span><span class="quick-copy"><strong>{label}</strong><small>{desc}</small></span>{icon("arrow")}</a>'
   for label,path,desc in actions)+'</div><a class="home-comm-link" href="/workspace/comm">협업 요청 확인</a></section>'
  b=''
  if u['team']=='본부장':
   b+='<section><h2>담당자별 업무 현황</h2><table><tr><th>담당자</th><th>업체</th><th>미완결 영업</th><th>미종결 협업</th></tr>'
   for a in companies(c,u):
    n=c.execute("SELECT count(*) FROM tracking WHERE customer=? AND coalesce(delivered,'')=''",(a['id'],)).fetchone()[0]; m=sum(x['customer']==a['id'] and x['state']!='종결' for x in rows); b+=f'<tr><td>{esc(a["uid"])}</td><td>{esc(a["name"])}</td><td>{n}</td><td>{m}</td></tr>'
   b+='</table></section>'
  from changes import change_dashboard
  counts, recent=change_dashboard(c,u)
  metrics=(*counts,('미종결 협업',pending),('미확인 알림',unread),('미확인 내부 발주',handoffs))
  pulse='<section class="pulse-strip"><div class="pulse-head"><h2>오늘 확인할 일</h2><span>WORK QUEUE</span></div><dl class="pulse-grid">'
  pulse+=''.join(f'<div class="pulse-item"><dt>{label}</dt><dd>{n}</dd></div>' for label,n in metrics)+'</dl></section>'
  lead='<p class="home-lead">제품과 공급조건의 변경사항을 확인하고, 담당자와 공유하세요.</p>'
  return render(u,'제품 변경 및 소통 홈',lead+'<div class="dash-grid">'+pulse+recent+quick+'</div>'+b)
@app.get('/workspace/comm')
def comm_list(r:Request,box:str='all',selected:str=''):
 with db() as c:
  u=user(r,c); box=box if box in ('all','in','out') else 'all'; rows=[]
  for x in c.execute('SELECT comm.*,customers.name FROM comm JOIN customers ON customers.id=comm.customer ORDER BY comm.id DESC'):
   if not allowed(c,u,x) or (box=='in' and u['id'] not in participants(x)-{x['sender']}) or (box=='out' and x['sender']!=u['id']): continue
   rows.append(('c'+str(x['id']),x['title'],x['name'],x['state'],x['body'],f'/workspace/comm/{x["id"]}',x['due']))
  for h in c.execute('SELECT handoffs.*,tracking.customer,customers.name FROM handoffs JOIN tracking ON tracking.id=handoffs.tracking JOIN customers ON customers.id=tracking.customer ORDER BY handoffs.id DESC'):
   if not (u['team']=='본부장' or u['id']=='qualitylead' or (u['team']=='영업' and any(a['id']==h['customer'] for a in companies(c,u)))): continue
   if (box=='in' and u['id']!='qualitylead') or (box=='out' and h['sender']!=u['id']): continue
   rows.append(('h'+str(h['id']),'내부 발주요청',h['name'],'접수 확인' if h['ack'] else '미확인',h['body'],'/workspace/inbox',''))
  chosen=next((x for x in rows if x[0]==selected),None) or (rows[0] if rows else None)
  b='<section><div class="toolbar"><a href="?box=all">전체</a><a href="?box=in">받은 요청</a><a href="?box=out">보낸 요청</a><input id="mail-search" placeholder="요청 검색" aria-label="요청 검색"></div><div class="mail-split"><nav class="mail-list">'
  for key,title,name,state,body,url,due in rows:
   overdue=' · 기한 초과' if due and due<date.today().isoformat() and state!='종결' else ''
   b+=f'<a class="mail-row" href="?box={box}&selected={key}" aria-current="{str(bool(chosen and chosen[0]==key)).lower()}"><strong>{esc(title)}</strong><small>{esc(name)} · {esc(state)}{overdue}</small></a>'
  b+='</nav><div class="mail-preview">'
  if chosen:
   key,title,name,state,body,url,due=chosen
   b+=f'<h2>{esc(title)}</h2><p>{esc(name)} · {esc(state)} · {esc(due)}</p><pre>{esc(body)}</pre><a class="primary" href="{url}">{"발주 상세" if key.startswith("h") else "상세 및 처리"}</a>'
  else: b+='<p>요청 없음</p>'
  return render(u,'통합 요청함',b+'</div></div></section>')
@app.get('/workspace/comm/new')
def new(r:Request,tracking:int=0,customer:int=0):
 with db() as c:
  u=user(r,c)
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  t=c.execute('SELECT * FROM tracking WHERE id=?',(tracking,)).fetchone() if tracking else None
  if tracking and not t: raise HTTPException(404)
  if t: scope(c,u,t['customer'])
  if customer: scope(c,u,customer)
  if customer and not any(a['id']==customer for a in companies(c,u)): raise HTTPException(404)
  opts=''.join(f'<option value="{a["id"]}" '+('selected' if (t['customer'] if t else customer)==a['id'] else '')+'>'+esc(a['name'])+'</option>' for a in companies(c,u))
  body=f'<section><form method="post">{hidden(u)}<input type="hidden" name="tracking" value="{tracking}"><label>업체</label><select name="customer">{opts}</select><label>요청 유형</label><select name="kind">'+''.join(f'<option>{k}</option>' for k in TARGETS)+'</select><label>제목</label><input name="title" required maxlength="200"><label>요청 내용</label><textarea name="body" required maxlength="10000">'+(esc(f"Cat.No.: {t['code']} / 제품: {t['product']} / Lot: {t['lot']}") if t else '')+'</textarea><label>검토 희망일</label><input type="date" name="due"><button>전달</button></form></section>'
  return render(u,'협업 요청 작성',body)
@app.post('/workspace/comm/new')
async def create(r:Request):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f)
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  cid=integer(f.get('customer')); scope(c,u,cid); tid=integer(f.get('tracking') or 0,0); kind=f.get('kind'); title=f.get('title','').strip(); body=f.get('body','').strip(); due=f.get('due','')
  if not c.execute('SELECT 1 FROM customers WHERE id=?',(cid,)).fetchone() or kind not in TARGETS or not 0<len(title)<=200 or not 0<len(body)<=10000: raise HTTPException(400)
  if tid and not c.execute('SELECT 1 FROM tracking WHERE id=? AND customer=?',(tid,cid)).fetchone(): raise HTTPException(403)
  if due:
   try: date.fromisoformat(due)
   except ValueError: raise HTTPException(400)
  i=c.execute('INSERT INTO comm(customer,tracking,sender,recipient,kind,title,body,due) VALUES(?,?,?,?,?,?,?,?)',(cid,tid or None,u['id'],TARGETS[kind],kind,title,body,due)).lastrowid
  for uid in {TARGETS[kind]}|({'qc'} if kind=='공동 협업' else set()):
   c.execute('INSERT INTO comm_receipts(request,uid) VALUES(?,?)',(i,uid)); alert(c,i,uid,'신규 요청: '+title)
 return redirect(f'/workspace/comm/{i}')
@app.get('/workspace/comm/{i}')
def detail(r:Request,i:int):
 with db() as c:
  u=user(r,c); x=item(c,u,i); b=f'<section><h2>{esc(x["title"])}</h2><p>{esc(x["name"])} · {esc(x["kind"])} · {esc(x["state"])}</p><pre style="white-space:pre-wrap">{esc(x["body"])}</pre></section><section><h2>소통 이력</h2>'
  for z in c.execute('SELECT * FROM comm_receipts WHERE request=?',(i,)): b+=f'<p>수신자 {esc(z["uid"])} · {esc(z["state"])}</p>'
  for e in c.execute('SELECT * FROM comm_events WHERE request=? ORDER BY id',(i,)): b+=f'<article class="message {"mine" if e["actor"]==u["id"] else ""}"><div class="message-meta">{esc(e["actor"])} · {esc(e["action"])} · {esc(e["created"])}</div><div class="message-body">{esc(e["body"])}</div></article>'
  for a in c.execute('SELECT id,name FROM comm_files WHERE request=?',(i,)): b+=f'<p><a href="/workspace/comm/file/{a["id"]}">{esc(a["name"])}</a></p>'
  if x['state']!='종결':
   receipt=c.execute('SELECT state FROM comm_receipts WHERE request=? AND uid=?',(i,u['id'])).fetchone()
   actions=['댓글']
   if receipt and receipt[0]=='미확인': actions.append('접수 확인')
   if receipt and receipt[0]=='처리중': actions.append('처리 결과')
   if u['team'] in ('영업','본부장') and x['state']=='결과 전달': actions.append('종결')
   if u['team']=='본부장': actions.append('본부장 지시')
   options_html=''.join('<option>'+a+'</option>' for a in actions)
   b+=f'<form method="post" action="/workspace/comm/{i}/event">{hidden(u)}<select name="action">{options_html}</select><textarea name="body" maxlength="10000"></textarea><button>기록</button></form><form method="post" action="/workspace/comm/{i}/file" enctype="multipart/form-data">{hidden(u)}<input type="file" name="file" required><button>첨부</button></form>'
  return render(u,'협업 요청 상세',b+'</section>')
@app.post('/workspace/comm/{i}/event')
async def event(r:Request,i:int):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f); c.execute('BEGIN IMMEDIATE'); x=item(c,u,i); a=f.get('action'); b=f.get('body','').strip(); state=x['state']; receiver=bool(c.execute('SELECT 1 FROM comm_receipts WHERE request=? AND uid=?',(i,u['id'])).fetchone()); owner=u['team'] in ('영업','본부장') and allowed(c,u,x)
  if state=='종결' or len(b)>10000: raise HTTPException(409)
  if a in ('접수 확인','처리 결과') and receiver:
   old='미확인' if a=='접수 확인' else '처리중'; nxt='처리중' if a=='접수 확인' else '결과 전달'
   if a=='처리 결과' and not b: raise HTTPException(400)
   if c.execute('UPDATE comm_receipts SET state=? WHERE request=? AND uid=? AND state=?',(nxt,i,u['id'],old)).rowcount!=1: raise HTTPException(409)
   states=[z[0] for z in c.execute('SELECT state FROM comm_receipts WHERE request=?',(i,))]; state='결과 전달' if all(z=='결과 전달' for z in states) else '처리중' 
  elif a=='종결' and owner and state=='결과 전달' and b: state='종결'
  elif a=='댓글' and b: pass
  elif a=='본부장 지시' and u['team']=='본부장' and b: pass
  else: raise HTTPException(409,'권한 또는 처리 순서 확인')
  c.execute('UPDATE comm SET state=? WHERE id=?',(state,i)); c.execute('INSERT INTO comm_events(request,actor,action,body) VALUES(?,?,?,?)',(i,u['id'],a,b))
  for uid in participants(x)-{u['id']}: alert(c,i,uid,a+': '+x['title'])
 return redirect(f'/workspace/comm/{i}')
@app.post('/workspace/comm/{i}/file')
async def upload(r:Request,i:int):
 with db() as c:
  u=user(r,c); x=item(c,u,i)
  if x['state']=='종결': raise HTTPException(409)
  f=await r.form(); csrf(u,f); file=f.get('file'); name=Path(getattr(file,'filename','')).name
  if Path(name).suffix.lower() not in ('.pdf','.xlsx','.png','.jpg','.txt'): raise HTTPException(400)
  data=await file.read(5*1024*1024+1)
  if not data or len(data)>5*1024*1024: raise HTTPException(400)
  c.execute('BEGIN IMMEDIATE'); x=item(c,u,i)
  if x['state']=='종결': raise HTTPException(409)
  c.execute('INSERT INTO comm_files(request,name,data,actor) VALUES(?,?,?,?)',(i,name,data,u['id']))
  for uid in participants(x)-{u['id']}: alert(c,i,uid,'첨부 추가: '+x['title'])
 return redirect(f'/workspace/comm/{i}')
@app.get('/workspace/comm/file/{fid}')
def download(r:Request,fid:int):
 with db() as c:
  u=user(r,c); a=c.execute('SELECT * FROM comm_files WHERE id=?',(fid,)).fetchone()
  if not a: raise HTTPException(404)
  item(c,u,a['request']); return Response(a['data'],media_type='application/octet-stream',headers={'Content-Disposition':"attachment; filename*=UTF-8''"+quote(a['name']),'X-Content-Type-Options':'nosniff','Cache-Control':'no-store'})
@app.get('/workspace/alerts')
def alerts(r:Request):
 with db() as c:
  u=user(r,c); b='<section><form method="post">'+hidden(u)+'<button>표시된 알림 읽음 처리</button></form>'
  for a in c.execute('SELECT comm_alerts.*,comm.customer,comm.sender,comm.recipient,comm.kind FROM comm_alerts JOIN comm ON comm.id=comm_alerts.request WHERE uid=? ORDER BY comm_alerts.id DESC',(u['id'],)):
   if allowed(c,u,a): b+=f'<p>{"읽음" if a["seen"] else "신규"} · <a href="/workspace/comm/{a["request"]}">{esc(a["body"])}</a> · {esc(a["created"])}</p>'
  from changes import share_unread, schedule_pending
  b+=f'<p><a href="/workspace/change-sharing">미확인 공유 변경사항 {share_unread(c,u)}건</a></p><p><a href="/workspace/change-schedule">적용 일정 확인 필요 {schedule_pending(c,u)}건</a></p>'
  return render(u,'알림센터',b+'</section>')
@app.post('/workspace/alerts')
async def read_alerts(r:Request):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f); c.execute('UPDATE comm_alerts SET seen=1 WHERE uid=?',(u['id'],))
 return redirect('/workspace/alerts')
