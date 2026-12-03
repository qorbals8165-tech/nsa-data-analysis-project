# Imported after legacy routes; scoped workspace is the default for sales users.
from app import *
from fastapi import Request
from starlette.responses import RedirectResponse
with db() as c:
 c.executescript('''CREATE TABLE IF NOT EXISTS customer_owners(customer INTEGER PRIMARY KEY REFERENCES customers(id),uid TEXT NOT NULL REFERENCES users(id)); CREATE TABLE IF NOT EXISTS customer_notes(id INTEGER PRIMARY KEY,customer INTEGER REFERENCES customers(id),actor TEXT,body TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS tracking(id INTEGER PRIMARY KEY,customer INTEGER REFERENCES customers(id),actor TEXT,contact TEXT,code TEXT,product TEXT,qty INTEGER,sample TEXT,received TEXT,quoted TEXT,quote_no TEXT,ordered TEXT,internal TEXT,order_no TEXT,order_notice TEXT,lot TEXT,coa TEXT,shipped TEXT,tracking_no TEXT,delivered TEXT,remark TEXT,detail TEXT); CREATE TABLE IF NOT EXISTS tracking_audit(id INTEGER PRIMARY KEY,tracking INTEGER,actor TEXT,body TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS handoffs(id INTEGER PRIMARY KEY,tracking INTEGER UNIQUE REFERENCES tracking(id),sender TEXT,body TEXT,created TEXT DEFAULT CURRENT_TIMESTAMP,ack TEXT);''')
 for uid,team in [('sales2','영업'),('director','본부장'),('qualitylead','품질지원')]:
  if not c.execute('SELECT 1 FROM users WHERE id=?',(uid,)).fetchone():
   salt=secrets.token_hex(16); c.execute('INSERT INTO users VALUES(?,?,?,?)',(uid,team,salt,pw('Demo-'+uid+'-2026!',salt)))
 c.execute("INSERT OR IGNORE INTO customer_owners VALUES(1,'sales')"); c.execute("INSERT OR IGNORE INTO customer_owners VALUES(2,'sales2')")
with db() as c:
 if 'revision' not in {x['name'] for x in c.execute('PRAGMA table_info(tracking)')}:
  c.execute('ALTER TABLE tracking ADD COLUMN revision INTEGER NOT NULL DEFAULT 0')
 c.execute('CREATE TRIGGER IF NOT EXISTS tracking_revision AFTER UPDATE ON tracking WHEN NEW.revision=OLD.revision BEGIN UPDATE tracking SET revision=OLD.revision+1 WHERE id=OLD.id; END')
FIELDS=[('contact','담당자'),('code','Cat.No.'),('product','제품명'),('qty','수량'),('sample','샘플 여부'),('received','요청접수'),('quoted','견적송부'),('quote_no','견적번호'),('ordered','발주접수'),('internal','내부발주'),('order_no','주문번호'),('order_notice','발주안내'),('lot','Lot'),('coa','성적서/CoA'),('shipped','출고안내'),('tracking_no','운송장번호'),('delivered','배송완료'),('remark','비고'),('detail','세부내용')]
DATES={'received','quoted','ordered','internal','order_notice','shipped','delivered'}
def scope(c,u,cid):
 if u['team'] not in ('본부장','관리자') and not (u['team']=='영업' and c.execute('SELECT 1 FROM customer_owners WHERE customer=? AND uid=?',(cid,u['id'])).fetchone()): raise HTTPException(403,'담당 업체만 접근 가능합니다')
def companies(c,u):
 return [x for x in c.execute('SELECT customers.*,customer_owners.uid FROM customers LEFT JOIN customer_owners ON customer_owners.customer=customers.id ORDER BY name') if u['team'] in ('본부장','관리자') or x['uid']==u['id']]
def workspace(u,title,b):
 from collaboration import render
 return render(u,title,body=b)
@app.middleware('http')
async def scoped_gate(r,call_next):
 # Fail closed on legacy endpoints until every customer query is scoped.
 if '/quality-mail' in r.url.path: return HTMLResponse('기존 메일 방식은 중단되었습니다. 새 업무 추적 페이지를 이용하세요.',403)
 if r.url.path not in ('/login','/logout') and not r.url.path.startswith('/workspace'):
  with db() as c:
   try: u=user(r,c)
   except HTTPException: return redirect('/login')
   if u['team'] in ('영업','품질지원','연구개발','QC','관리자'):
    if r.url.path=='/': return redirect('/workspace/home')
    return HTMLResponse('개인별 권한 보호를 위해 기존 메뉴 접근을 제한합니다. <a href="/workspace">업무 추적</a>',403)
   if u['team']=='본부장' and r.url.path=='/': return redirect('/workspace/home')
 return await call_next(r)
@app.get('/legacy')
def legacy(r:Request):
 with db() as c:
  u=user(r,c)
  if u['team']!='본부장': raise HTTPException(403)
  return raw_page('기존 기능','<section><a href="/workspace">업무 추적</a> · 기존 메뉴는 좌측에서 선택하세요.</section>')
@app.get('/workspace')
def tracking_list(r:Request):
 with db() as c:
  u=user(r,c);
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  cs=companies(c,u); ids={x['id'] for x in cs}; b='<section><div class="toolbar"><a class="primary" href="/workspace/edit/0">+ 업무 등록</a><input id="track-search" aria-label="업무 검색" placeholder="업체, 제품, Lot 검색"><select id="track-status" aria-label="상태 필터"><option value="">전체 상태</option><option>견적 진행</option><option>진행중</option><option>배송확인</option><option>완결</option></select><span id="track-count"></span><span id="cell-feedback" role="status"></span></div><div class="table-scroll"><table class="tracking-table"><tr><th>종결 여부</th><th>업체명</th>'+''.join('<th>'+v+'</th>' for k,v in FIELDS)+'</tr>'
  for x in c.execute('SELECT tracking.*,customers.name FROM tracking JOIN customers ON customers.id=tracking.customer ORDER BY tracking.id DESC'):
   if x['customer'] not in ids: continue
   status='완결' if x['delivered'] else '배송확인' if x['shipped'] else '진행중' if x['ordered'] else '견적 진행'
   b+=f'<tr data-id="{x["id"]}"><td><a href="/workspace/edit/{x["id"]}"><span class="status">{status}</span></a></td><td>{esc(x["name"])}</td>'+''.join(f'<td data-field="{k}">'+(f'<button type="button" class="cell-edit" data-value="{esc(x[k])}">{esc(x[k]) or "—"}</button>' if k in QUICK_FIELDS else esc(x[k]))+'</td>' for k,v in FIELDS)+'</tr>'
  return workspace(u,'개인별 영업 업무 추적',b+'</table></div><p>셀을 클릭하여 비고·담당자·참조번호 등을 수정할 수 있습니다. 처리일 및 발주정보는 상세 화면에서 관리합니다.</p>'+hidden(u)+'</section>')
@app.get('/workspace/edit/{tid}')
def edit(r:Request,tid:int):
 with db() as c:
  u=user(r,c); x=c.execute('SELECT * FROM tracking WHERE id=?',(tid,)).fetchone() if tid else None
  if tid and not x: raise HTTPException(404)
  if x: scope(c,u,x['customer'])
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  b=f'<section><form method="post">{hidden(u)}<input type="hidden" name="revision" value="{x['revision'] if x else 0}"><label>업체명</label><select name="customer">'+''.join(f'<option value="{a["id"]}" '+('selected' if x and x['customer']==a['id'] else '')+'>'+esc(a['name'])+'</option>' for a in companies(c,u))+'</select>'
  groups=[('관련 정보',FIELDS[:5]),('견적',FIELDS[5:8]),('발주',FIELDS[8:12]),('배송 및 완료',FIELDS[12:17]),('비고 및 세부내용',FIELDS[17:])]
  for title,fields in groups:
   b+=f'<fieldset class="edit-group"><legend>{title}</legend><div class="field-grid">'
   for k,v in fields:
    val=x[k] if x else ''; typ='date' if k in DATES else 'number' if k=='qty' else 'text'; ro='readonly' if k=='internal' or (x and x['internal'] and k in ('code','product','qty','ordered')) else ''; req='required' if k in ('code','product','qty') else ''
    b+=f'<div class="field"><label for="f-{k}">{v}</label>'
    if k in ('remark','detail'): b+=f'<textarea id="f-{k}" name="{k}">{esc(val)}</textarea>'
    else: b+=f'<input id="f-{k}" type="{typ}" name="{k}" value="{esc(val)}" {ro} {req} '+('min="1" step="1"' if k=='qty' else '')+'>'
    b+='</div>'
   b+='</div></fieldset>'
  b+='<div class="save-bar"><span id="dirty-state" role="status">변경사항 없음</span><a href="/workspace">목록으로</a><button>저장</button></div></form></section>'
  if x: b+=f'<section><a href="/workspace/comm/new?tracking={tid}">관련 협업 요청 작성</a></section>'
  if x and x['ordered'] and not x['internal']: b+=f'<section><a href="/workspace/send/{tid}">품질지원 리더께 내부 발주요청</a></section>'
  if x and x['internal']: b+='<section>내부 발주 전달 완료 · <a href="/workspace/inbox">접수 상태 확인</a></section>'
  return workspace(u,'업무 입력',b)
@app.post('/workspace/edit/{tid}')
async def save_tracking(r:Request,tid:int):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f); cid=integer(f.get('customer')); scope(c,u,cid)
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  c.execute('BEGIN IMMEDIATE')
  if not c.execute('SELECT 1 FROM customers WHERE id=?',(cid,)).fetchone(): raise HTTPException(400,'업체 확인')
  old=c.execute('SELECT * FROM tracking WHERE id=?',(tid,)).fetchone() if tid else None
  if tid and not old: raise HTTPException(404)
  if old: scope(c,u,old['customer']);
  if old and str(old['revision'])!=f.get('revision'): raise HTTPException(409,'다른 변경사항이 저장되었습니다. 입력 내용을 별도로 복사한 후 새로고침하세요.')
  if old and old['customer']!=cid: raise HTTPException(409,'업체 변경 불가')
  vals={k:f.get(k,'').strip() for k,v in FIELDS}; vals['internal']=old['internal'] if old else ''; vals['qty']=integer(vals['qty']);
  if not vals['code'] or not vals['product']: raise HTTPException(400,'제품정보 필요')
  for k in DATES:
   if vals[k]:
    try: d=date.fromisoformat(vals[k]); assert d<=date.today()
    except (ValueError,AssertionError): raise HTTPException(400,'실제 처리일 확인')
  if vals['delivered'] and not vals['shipped'] or vals['shipped'] and not vals['internal']: raise HTTPException(409,'내부발주 및 출고안내 순서 확인')
  if old and old['internal'] and any(str(vals[k])!=str(old[k]) for k in ('code','product','qty','ordered')): raise HTTPException(409,'전달된 발주정보 변경은 별도 협의 필요')
  keys=list(vals); args=list(vals.values())
  if tid: c.execute('UPDATE tracking SET '+','.join(k+'=?' for k in keys)+' WHERE id=?',args+[tid])
  else: tid=c.execute('INSERT INTO tracking(customer,actor,'+','.join(keys)+') VALUES('+','.join('?' for _ in range(len(keys)+2))+')',[cid,u['id']]+args).lastrowid
  c.execute('INSERT INTO tracking_audit(tracking,actor,body) VALUES(?,?,?)',(tid,u['id'],str(dict(vals))))
 return redirect('/workspace/edit/'+str(tid))
@app.get('/workspace/notes')
def notes(r:Request):
 with db() as c:
  u=user(r,c); b=''
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  for a in companies(c,u):
   b+=f'<section><h2>{esc(a["name"])} · {esc(a["uid"])}</h2>'+''.join('<p>'+esc(n['created'])+' · '+esc(n['actor'])+' · '+esc(n['body'])+'</p>' for n in c.execute('SELECT * FROM customer_notes WHERE customer=? ORDER BY id DESC',(a['id'],)))+f'<form method="post">{hidden(u)}<input type="hidden" name="customer" value="{a["id"]}"><textarea name="body" required></textarea><button>특이사항 추가</button></form></section>'
  return workspace(u,'업체별 특이사항',b)
@app.post('/workspace/notes')
async def note_save(r:Request):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f); cid=integer(f.get('customer')); scope(c,u,cid);
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  body=f.get('body','').strip()
  if not body or len(body)>5000: raise HTTPException(400)
  c.execute('INSERT INTO customer_notes(customer,actor,body) VALUES(?,?,?)',(cid,u['id'],body))
 return redirect(f'/workspace/customers/{cid}' if f.get('return_customer')=='1' else '/workspace/notes')
@app.get('/workspace/send/{tid}')
def send_page(r:Request,tid:int):
 with db() as c:
  u=user(r,c); x=c.execute('SELECT * FROM tracking WHERE id=?',(tid,)).fetchone()
  if not x: raise HTTPException(404)
  scope(c,u,x['customer']);
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  b=f'<section><p>{esc(x["code"])} / {esc(x["product"])} / {x["qty"]}</p><form method="post">{hidden(u)}'
  for k,v in [('spec','규격')]+QUALITY_FIELDS: b+=f'<label>{v}</label><input name="{k}" required>'
  return workspace(u,'품질지원 리더 내부 전달',b+'<button>프로그램 내부 전달 확정</button></form></section>')
@app.post('/workspace/send/{tid}')
async def send(r:Request,tid:int):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f); c.execute('BEGIN IMMEDIATE'); x=c.execute('SELECT tracking.*,customers.name FROM tracking JOIN customers ON customers.id=tracking.customer WHERE tracking.id=?',(tid,)).fetchone()
  if not x: raise HTTPException(404)
  scope(c,u,x['customer'])
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  if not x['ordered'] or x['internal']: raise HTTPException(409,'발주접수 또는 중복 전달 확인')
  fields=[('spec','규격')]+QUALITY_FIELDS
  if any(not f.get(k,'').strip() for k,v in fields): raise HTTPException(400,'필수 정보 확인')
  body='\n'.join([x['name'],x['code'],x['product'],str(x['qty'])]+[v+': '+f[k] for k,v in fields]); c.execute('INSERT INTO handoffs(tracking,sender,body) VALUES(?,?,?)',(tid,u['id'],body)); c.execute('UPDATE tracking SET internal=? WHERE id=?',(date.today().isoformat(),tid))
 return redirect('/workspace/edit/'+str(tid))
@app.get('/workspace/inbox')
def inbox(r:Request):
 with db() as c:
  u=user(r,c); b=''
  if u['team'] not in ('영업','본부장','품질지원'): raise HTTPException(403)
  for x in c.execute('SELECT handoffs.*,tracking.customer FROM handoffs JOIN tracking ON tracking.id=handoffs.tracking ORDER BY handoffs.id DESC'):
   if u['team'] not in ('품질지원','본부장') and x['customer'] not in {a['id'] for a in companies(c,u)}: continue
   b+=f'<section><h2>발주요청 #{x["id"]} · {esc(x["sender"])}</h2><pre>{esc(x["body"])}</pre><p>{esc(x["ack"] or "미확인")}</p>'
   if u['id']=='qualitylead' and not x['ack']: b+=f'<form method="post" action="/workspace/ack/{x["id"]}">{hidden(u)}<button>접수 확인</button></form>'
   b+='</section>'
  return workspace(u,'품질지원팀 내부 발주함',b or '<section>요청 없음</section>')
@app.post('/workspace/ack/{hid}')
async def ack(r:Request,hid:int):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f)
  if u['id']!='qualitylead': raise HTTPException(403)
  if c.execute('UPDATE handoffs SET ack=CURRENT_TIMESTAMP WHERE id=? AND ack IS NULL',(hid,)).rowcount!=1: raise HTTPException(409)
 return redirect('/workspace/inbox')
@app.get('/workspace/owners')
def owners(r:Request):
 with db() as c:
  u=user(r,c)
  if u['team']!='본부장': raise HTTPException(403)
  b=''
  for a in companies(c,u):
   b+=f'<section><form method="post">{hidden(u)}{esc(a["name"])} · {esc(a["uid"])}<input type="hidden" name="customer" value="{a["id"]}"><select name="uid">'+''.join(f'<option>{esc(x[0])}</option>' for x in c.execute("SELECT id FROM users WHERE team='영업'"))+'</select><button>담당 배정</button></form></section>'
  return workspace(u,'담당 업체 배정',b)
@app.post('/workspace/owners')
async def assign(r:Request):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f)
  if u['team']!='본부장': raise HTTPException(403)
  if not c.execute("SELECT 1 FROM users WHERE id=? AND team='영업'",(f.get('uid'),)).fetchone(): raise HTTPException(400)
  c.execute('INSERT INTO customer_owners VALUES(?,?) ON CONFLICT(customer) DO UPDATE SET uid=excluded.uid',(integer(f.get('customer')),f['uid']))
 return redirect('/workspace/owners')

QUICK_FIELDS={'contact','quote_no','order_no','lot','coa','tracking_no','remark','detail'}
@app.post('/workspace/cell/{tid}')
async def quick_cell(r:Request,tid:int):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f)
  if u['team'] not in ('영업','본부장'): raise HTTPException(403)
  c.execute('BEGIN IMMEDIATE'); x=c.execute('SELECT * FROM tracking WHERE id=?',(tid,)).fetchone()
  if not x: raise HTTPException(404)
  scope(c,u,x['customer']); k=f.get('field'); val=f.get('value','').strip()
  if k not in QUICK_FIELDS or len(val)>5000: raise HTTPException(400,'수정 항목 확인')
  if str(x[k] or '')!=f.get('previous',''): raise HTTPException(409,'다른 사용자가 수정했습니다. 새로고침 후 다시 시도하세요.')
  c.execute('UPDATE tracking SET '+k+'=? WHERE id=?',(val,tid)); c.execute('INSERT INTO tracking_audit(tracking,actor,body) VALUES(?,?,?)',(tid,u['id'],str({k:val})))
 return {'value':val}
