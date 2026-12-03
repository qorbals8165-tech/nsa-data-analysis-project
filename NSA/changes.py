from overview import *
with db() as c:
 c.executescript('''CREATE TABLE IF NOT EXISTS product_changes(id INTEGER PRIMARY KEY,code TEXT NOT NULL REFERENCES products(code),customer INTEGER REFERENCES customers(id),field TEXT NOT NULL,before_value TEXT NOT NULL,after_value TEXT NOT NULL,effective TEXT NOT NULL,evidence TEXT NOT NULL,actor TEXT NOT NULL,created TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS change_reads(change_id INTEGER REFERENCES product_changes(id),uid TEXT REFERENCES users(id),seen TEXT DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(change_id,uid));''')
FIELDS_CHANGE=('규격','제품 사양','공급단가','MOQ','공급조건','기타')
def can_product(c,u,code):
 p=c.execute('SELECT owner FROM catalog_policy WHERE code=?',(code,)).fetchone()
 return not p or p[0] is None or u['team']=='본부장' or (u['team']=='영업' and any(a['id']==p[0] for a in companies(c,u)))
def can_change(c,u,x):
 return can_product(c,u,x['code']) and (x['customer'] is None or u['team']=='본부장' or (u['team']=='영업' and any(a['id']==x['customer'] for a in companies(c,u))))
def change_rows(c,u):
 return [x for x in c.execute('SELECT product_changes.*,products.name,customers.name AS company FROM product_changes JOIN products USING(code) LEFT JOIN customers ON customers.id=product_changes.customer ORDER BY product_changes.id DESC') if can_change(c,u,x)]
def change_dashboard(c,u):
 rows=change_rows(c,u); unread=sum(not c.execute('SELECT 1 FROM change_reads WHERE change_id=? AND uid=?',(x['id'],u['id'])).fetchone() for x in rows); future=sum(x['effective']>local_day().isoformat() for x in rows)
 recent='<section class="home-recent"><div class="home-panel-head"><h2>최근 제품·공급조건 변경</h2><p>최근 등록된 변경사항 최대 5건</p></div>'
 recent+=table(['제품','업체','항목','변경 후','적용일'],[[esc(x['code']),esc(x['company'] or '공통'),esc(x['field']),esc(x['after_value']),esc(x['effective'])] for x in rows[:5]])
 recent+='<a class="section-link" href="/workspace/changes">전체 변경 이력 및 확인 <span aria-hidden="true">→</span></a></section>'
 return (('미확인 제품 변경',unread),('적용 예정',future)),recent
def change_summary(c,u):
 counts,recent=change_dashboard(c,u)
 return '<div class="metrics">'+''.join(f'<div class="metric">{label}<strong>{n}</strong></div>' for label,n in counts)+'</div>'+recent
@app.get('/workspace/catalog')
def catalog(r:Request,q:str=''):
 with db() as c:
  u=user(r,c); rows=[]
  for x in c.execute('SELECT products.*,specs.spec FROM products LEFT JOIN specs USING(code) ORDER BY code'):
   if can_product(c,u,x['code']) and q.casefold() in ' '.join(str(v or '') for v in x).casefold(): rows.append([esc(x[k]) for k in ('code','name','alias','spec')])
  return render(u,'제품 정보 검색',f'<section><form><input name="q" value="{esc(q)}" placeholder="Cat.No. / 제품명 / 약칭"><button>검색</button></form>'+table(['Cat.No.','제품명','약칭','규격'],rows)+'</section>')
@app.get('/workspace/changes')
def changes(r:Request,customer:int=0):
 with db() as c:
  u=user(r,c); rows=change_rows(c,u); b=change_summary(c,u)
  if customer: sales_only(u); scope(c,u,customer); rows=[x for x in rows if x['customer']==customer]
  if u['team'] in ('영업','본부장'):
   opts=''.join(f'<option value="{esc(x[0])}">{esc(x[0])} · {esc(x[1])}</option>' for x in c.execute('SELECT code,name FROM products') if can_product(c,u,x[0]))
   cs=''.join(f'<option value="{a["id"]}" {"selected" if customer==a["id"] else ""}>{esc(a["name"])}</option>' for a in companies(c,u))
   b+=f'<section><h2>확정된 변경사항 기록</h2><form method="post">{hidden(u)}<label>제품</label><select name="code">{opts}</select><label>적용 대상</label><select name="customer">'+('<option value="0">공통 (본부장 등록)</option>' if u['team']=='본부장' else '')+cs+'</select><label>항목</label><select name="field">'+''.join(f'<option>{v}</option>' for v in FIELDS_CHANGE)+'</select><label>변경 전</label><textarea name="before_value" required></textarea><label>변경 후</label><textarea name="after_value" required></textarea><label>적용일</label><input type="date" name="effective" required><label>확정 근거</label><textarea name="evidence" required></textarea><button>변경 기록 추가</button></form></section>'
  for x in rows:
   seen=c.execute('SELECT seen FROM change_reads WHERE change_id=? AND uid=?',(x['id'],u['id'])).fetchone()
   b+=f'<section><h2>{esc(x["code"])} · {esc(x["field"])} · {esc(x["company"] or "공통")}</h2><p>변경 전: {esc(x["before_value"])}</p><p>변경 후: {esc(x["after_value"])}</p><p>적용일 {esc(x["effective"])} · 등록자 {esc(x["actor"])} · 등록일 {esc(x["created"])}</p><p>근거: {esc(x["evidence"])}</p>'+(f'<p>확인: {esc(seen[0])}</p>' if seen else f'<form method="post" action="/workspace/changes/{x["id"]}/read">{hidden(u)}<button>내용 확인</button></form>')+'</section>'
  return render(u,'제품 및 공급조건 변경 이력',b)
@app.post('/workspace/changes')
async def save_change(r:Request):
 f=await form(r)
 with db() as c:
  u=user(r,c); sales_only(u); csrf(u,f); cid=integer(f.get('customer'),0); code=f.get('code',''); field=f.get('field',''); vals=[f.get(k,'').strip() for k in ('before_value','after_value','evidence')]
  if cid: scope(c,u,cid)
  elif u['team']!='본부장': raise HTTPException(403)
  if not c.execute('SELECT 1 FROM products WHERE code=?',(code,)).fetchone() or not can_product(c,u,code) or (cid and not eligible(c,cid,code)) or (not cid and c.execute('SELECT 1 FROM catalog_policy WHERE code=? AND owner IS NOT NULL',(code,)).fetchone()): raise HTTPException(400)
  if field not in FIELDS_CHANGE or any(not v or len(v)>5000 for v in vals) or vals[0]==vals[1]: raise HTTPException(400)
  try: effective=date.fromisoformat(f.get('effective','')).isoformat()
  except ValueError: raise HTTPException(400)
  c.execute('INSERT INTO product_changes(code,customer,field,before_value,after_value,effective,evidence,actor) VALUES(?,?,?,?,?,?,?,?)',(code,cid or None,field,vals[0],vals[1],effective,vals[2],u['id']))
 return redirect('/workspace/changes')
@app.post('/workspace/changes/{id}/read')
async def read_change(r:Request,id:int):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f); x=c.execute('SELECT * FROM product_changes WHERE id=?',(id,)).fetchone()
  if not x or not can_change(c,u,x): raise HTTPException(403)
  c.execute('INSERT OR IGNORE INTO change_reads(change_id,uid) VALUES(?,?)',(id,u['id']))
 return redirect(f'/workspace/change-sharing/{id}' if f.get('return_detail')=='1' else '/workspace/changes')

@app.get('/workspace/conditions')
def conditions(r:Request,customer:int=0,code:str=''):
 from urllib.parse import urlencode
 with db() as c:
  u=user(r,c); sales_only(u)
  cs=companies(c,u)
  if customer:
   scope(c,u,customer)
   if not any(a['id']==customer for a in cs): raise HTTPException(404)
  products=[p for p in c.execute('SELECT * FROM products ORDER BY code') if can_product(c,u,p['code']) and (not customer or eligible(c,customer,p['code']))]
  opts=lambda items,selected: ''.join(f'<option value="{esc(v)}" {"selected" if v==selected else ""}>{esc(label)}</option>' for v,label in items)
  b='<section><p>NSA 참고용 기록입니다. ERP 공식 조건과 대조 후 사용하세요. 미등록 조건은 추정하지 않습니다.</p><form method="get"><label>업체</label><select name="customer"><option value="0">선택</option>'+opts([(a['id'],a['name']) for a in cs],customer)+'</select><label>제품</label><select name="code"><option value="">선택</option>'+opts([(p['code'],p['code']+' · '+p['name']) for p in products],code)+'</select><button>조회</button></form></section>'
  if not customer or not code: return render(u,'업체별 제품 공급조건',b)
  if not any(p['code']==code for p in products): raise HTTPException(403,'조회할 수 없는 제품')
  today=local_day().isoformat()
  rows=[x for x in change_rows(c,u) if x['code']==code and x['customer'] in (None,customer)]
  b+=f'<section><h2>현재 적용 기록 · {esc(today)}</h2><p>업체별 기록을 공통 기록보다 우선 표시합니다. 같은 적용일의 상충 기록은 확인이 필요합니다. 변경 전 값은 현재 조건으로 추정하지 않습니다. 적용일 기준 기록이며 실제 적용 확인 또는 ERP 공식 조건을 의미하지 않습니다.</p>'
  current=[]
  for field in FIELDS_CHANGE:
   applicable=[x for x in rows if x['field']==field and x['effective']<=today]
   specific=[x for x in applicable if x['customer']==customer]
   pool=specific or applicable
   latest=max((x['effective'] for x in pool),default='')
   matches=[x for x in pool if x['effective']==latest]
   if not matches: current.append([esc(field),'미등록 / 확인 필요','—','—']); continue
   value=' / '.join(sorted({x['after_value'] for x in matches}))
   current.append([esc(field),esc(('상충 기록: ' if len({x['after_value'] for x in matches})>1 else '')+value),esc(latest), '업체별' if specific else '공통'])
  b+=table(['항목','현재 적용 기록','적용일','범위'],current)+'</section>'
  b+='<section><h2>기존 공급조건 자료 (별도 참고)</h2><p>변경 이력과 자동 병합하지 않습니다. 수량별 단가는 전체 구간을 표시합니다.</p>'
  legacy=[]
  for x in c.execute('SELECT * FROM terms WHERE customer=? AND code=? ORDER BY effective DESC',(customer,code)):
   legacy.append([esc(x['effective']),esc(x['moq']),esc(x['price']),esc(x['note']), '예정' if x['effective']>today else '기존 자료'])
  for x in c.execute('SELECT * FROM schedules WHERE customer=? AND code=? ORDER BY effective DESC',(customer,code)):
   tiers=' / '.join(f'{t[0]} 이상: {t[1]}' for t in c.execute('SELECT minimum,price FROM tiers WHERE schedule=? ORDER BY minimum',(x['id'],)))
   legacy.append([esc(x['effective']),esc(x['minimum']),esc(tiers or '미등록'),esc(('계약 체결' if x['contract'] else '계약 미체결')+' · '+(x['note'] or '')), '예정' if x['effective']>today else '기존 자료'])
  b+=table(['적용일','MOQ','단가','근거','구분'],legacy)+'</section>'
  for title,subset in [('향후 적용 예정',[x for x in rows if x['effective']>today]),('과거 및 현재 변경 이력',[x for x in rows if x['effective']<=today])]:
   b+='<section><h2>'+title+'</h2>'+table(['적용일','범위','항목','변경 전','변경 후','근거','등록자'],[[esc(x['effective']),esc(x['company'] or '공통'),esc(x['field']),esc(x['before_value']),esc(x['after_value']),esc(x['evidence']),esc(x['actor'])] for x in sorted(subset,key=lambda x:(x['effective'],x['id']),reverse=title.startswith('과거'))])+'</section>'
  b+=f'<section><a href="/workspace/changes?{urlencode({"customer":customer})}">변경 이력 등록 및 확인</a></section>'
  return render(u,'업체별 제품 공급조건',b)

# Explicit distribution: never expands customer-specific access.
with db() as c:
 c.executescript('''CREATE TABLE IF NOT EXISTS change_shares(change_id INTEGER NOT NULL REFERENCES product_changes(id),uid TEXT NOT NULL REFERENCES users(id),sender TEXT NOT NULL REFERENCES users(id),sent TEXT DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(change_id,uid));''')
def share_candidates(c,u,x):
 return [v for v in c.execute('SELECT id,team FROM users ORDER BY team,id') if v['id']!=u['id'] and can_change(c,v,x)]
def shared_rows(c,u):
 return [x for x in change_rows(c,u) if c.execute('SELECT 1 FROM change_shares WHERE change_id=? AND uid=?',(x['id'],u['id'])).fetchone()]
def share_unread(c,u):
 return sum(not c.execute('SELECT 1 FROM change_reads WHERE change_id=? AND uid=?',(x['id'],u['id'])).fetchone() for x in shared_rows(c,u))
@app.get('/workspace/change-sharing')
def sharing(r:Request):
 with db() as c:
  u=user(r,c); b='<section><h2>받은 변경사항</h2><p>확인 버튼은 내용 확인이며 ERP 반영 또는 적용 완료를 의미하지 않습니다.</p>'
  for x in shared_rows(c,u):
   seen=c.execute('SELECT seen FROM change_reads WHERE change_id=? AND uid=?',(x['id'],u['id'])).fetchone()
   b+=f'<p>{esc(x["code"])} · {esc(x["field"])} · {esc(x["company"] or "공통")} · {esc(x["effective"])} · '+('확인 완료' if seen else '미확인')+f' · <a href="/workspace/change-sharing/{x["id"]}">내용 보기</a></p>'
  b+='</section><section><h2>적용 예정 변경사항</h2>'+table(['제품','업체','항목','적용일'],[[esc(x['code']),esc(x['company'] or '공통'),esc(x['field']),esc(x['effective'])] for x in change_rows(c,u) if x['effective']>local_day().isoformat()])+'</section>'
  if u['team'] in ('영업','본부장'):
   b+='<section><h2>공유 및 확인 현황</h2>'+table(['제품','업체','항목','관리'],[[esc(x['code']),esc(x['company'] or '공통'),esc(x['field']),f'<a href="/workspace/change-sharing/{x["id"]}">공유 및 확인 현황</a>'] for x in change_rows(c,u) if u['team']=='본부장' or x['actor']==u['id']])+'</section>'
  return render(u,'변경사항 공유 및 적용 예정',b)
@app.get('/workspace/change-sharing/{id}')
def sharing_detail(r:Request,id:int):
 with db() as c:
  u=user(r,c); x=c.execute('SELECT * FROM product_changes WHERE id=?',(id,)).fetchone()
  if not x or not can_change(c,u,x): raise HTTPException(403)
  manage=u['team']=='본부장' or x['actor']==u['id']
  seen=c.execute('SELECT seen FROM change_reads WHERE change_id=? AND uid=?',(id,u['id'])).fetchone()
  acknowledgment=(f'<p class="read-confirmed"><span class="status done">내용 확인 완료</span> <small>{esc(seen["seen"])}</small></p>' if seen else
                  f'<form method="post" action="/workspace/changes/{id}/read">{hidden(u)}<input type="hidden" name="return_detail" value="1"><button>내용 확인</button></form>')
  b=f'<section><h2>{esc(x["code"])} · {esc(x["field"])}</h2><p>변경 전: {esc(x["before_value"])}</p><p>변경 후: {esc(x["after_value"])}</p><p>적용일: {esc(x["effective"])}</p><p>근거: {esc(x["evidence"])}</p>' + acknowledgment + '</section>'
  if manage:
   b+='<section><h2>공유 대상 지정</h2><p>업체별 조건은 기존 접근권한을 가진 사용자에게만 공유합니다. 공통 변경은 유관부서에 공유 가능합니다.</p>'
   opts=''.join(f'<option value="{esc(v["id"])}">{esc(v["team"])} · {esc(v["id"])}</option>' for v in share_candidates(c,u,x))
   if opts: b+=f'<form method="post">{hidden(u)}<select name="recipient">{opts}</select><button>공유</button></form>'
   rows=c.execute('SELECT s.*,r.seen FROM change_shares s LEFT JOIN change_reads r ON r.change_id=s.change_id AND r.uid=s.uid WHERE s.change_id=? ORDER BY s.uid',(id,))
   b+=table(['수신자','공유자','공유 시각','내용 확인'],[[esc(v['uid']),esc(v['sender']),esc(v['sent']),esc(v['seen'] or '미확인')] for v in rows])+'</section>'
  return render(u,'변경사항 상세',b)
@app.post('/workspace/change-sharing/{id}')
async def share_change(r:Request,id:int):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f); c.execute('BEGIN IMMEDIATE'); x=c.execute('SELECT * FROM product_changes WHERE id=?',(id,)).fetchone()
  if not x or not can_change(c,u,x) or not (u['team']=='본부장' or x['actor']==u['id']): raise HTTPException(403)
  uid=f.get('recipient','')
  if uid not in {v['id'] for v in share_candidates(c,u,x)}: raise HTTPException(403)
  c.execute('INSERT OR IGNORE INTO change_shares(change_id,uid,sender) VALUES(?,?,?)',(id,uid,u['id']))
 return redirect(f'/workspace/change-sharing/{id}')

# Application verification is independent of reading and never writes ERP.
from datetime import timedelta, datetime, timezone
with db() as c:
 c.execute('CREATE TABLE IF NOT EXISTS change_applied(change_id INTEGER PRIMARY KEY REFERENCES product_changes(id),uid TEXT NOT NULL REFERENCES users(id),evidence TEXT NOT NULL,verified TEXT DEFAULT CURRENT_TIMESTAMP)')
def local_day():
 return datetime.now(timezone(timedelta(hours=9))).date()
def schedule_rows(c,u):
 today=local_day(); result=[]
 for x in change_rows(c,u):
  applied=c.execute('SELECT * FROM change_applied WHERE change_id=?',(x['id'],)).fetchone()
  delta=(date.fromisoformat(x['effective'])-today).days
  status='적용 확인 완료' if applied else ('후속 확인 필요' if delta<0 else '적용일 도래' if delta==0 else '적용 예정')
  recipients=[v for v in c.execute('SELECT s.uid,r.seen,users.team FROM change_shares s JOIN users ON users.id=s.uid LEFT JOIN change_reads r ON r.change_id=s.change_id AND r.uid=s.uid WHERE s.change_id=?',(x['id'],)) if can_change(c,{'id':v['uid'],'team':v['team']},x)]
  result.append((x,delta,status,applied,recipients))
 return sorted(result,key=lambda v:(v[1],v[0]['id']))
def schedule_pending(c,u):
 return sum(not applied and delta<=7 and (u['team']=='본부장' or x['actor']==u['id'] or any(v['uid']==u['id'] for v in recipients)) for x,delta,status,applied,recipients in schedule_rows(c,u))
@app.get('/workspace/change-schedule')
def change_schedule(r:Request,status:str='',customer:int=0):
 with db() as c:
  u=user(r,c)
  if customer: sales_only(u); scope(c,u,customer)
  rows=[v for v in schedule_rows(c,u) if not customer or v[0]["customer"]==customer]
  states=('적용 예정','적용일 도래','후속 확인 필요','적용 확인 완료')
  b='<section><p>한국 시간 기준 · 적용일 7일 전부터 일정 알림에 표시합니다. 내용 확인과 적용 확인은 별개입니다. ERP 자동 반영 없음.</p><div class="metrics">'+''.join(f'<div class="metric">{s}<strong>{sum(v[2]==s for v in rows)}</strong></div>' for s in states)+'</div><form method="get"><input type="hidden" name="customer" value="'+str(customer)+'"><label>상태</label><select name="status"><option value="">전체</option>'+''.join(f'<option {"selected" if s==status else ""}>{s}</option>' for s in states)+'</select><button>조회</button></form></section>'
  for x,delta,state,applied,recipients in rows:
   if (status and state!=status) or (customer and x['customer']!=customer): continue
   manage=u['team']=='본부장' or x['actor']==u['id']
   b+=f'<section><h2>{esc(x["code"])} · {esc(x["company"] or "공통")} · {esc(x["field"])}</h2><p>{state} · {esc(x["effective"])} · 등록자 {esc(x["actor"])}</p><p>{esc(x["before_value"])} → {esc(x["after_value"])}</p><a href="/workspace/change-sharing/{x["id"]}">변경 상세</a>'
   if manage:
    b+='<p>공유 확인 '+str(sum(bool(v['seen']) for v in recipients))+'/'+str(len(recipients))+' · 미확인: '+esc(', '.join(v['uid'] for v in recipients if not v['seen']) or '없음')+'</p>'
   if applied: b+=f'<p>적용 확인: {esc(applied["uid"])} · {esc(applied["verified"])} · {esc(applied["evidence"])}</p>'
   elif manage and delta<=0: b+=f'<form method="post" action="/workspace/change-schedule/{x["id"]}/verify">{hidden(u)}<label>실제 적용 확인 근거</label><textarea name="evidence" required maxlength="5000"></textarea><button>적용 확인 기록</button></form>'
   b+='</section>'
  return render(u,'본부장 변경사항 통합 현황' if u['team']=='본부장' else '변경사항 적용 일정',b)
@app.post('/workspace/change-schedule/{id}/verify')
async def verify_application(r:Request,id:int):
 f=await form(r)
 with db() as c:
  u=user(r,c); csrf(u,f); c.execute('BEGIN IMMEDIATE')
  x=c.execute('SELECT * FROM product_changes WHERE id=?',(id,)).fetchone()
  if not x or not can_change(c,u,x) or not (u['team']=='본부장' or x['actor']==u['id']): raise HTTPException(403)
  evidence=f.get('evidence','').strip()
  if not evidence or len(evidence)>5000 or date.fromisoformat(x['effective'])>local_day(): raise HTTPException(400)
  if c.execute('SELECT 1 FROM change_applied WHERE change_id=?',(id,)).fetchone(): raise HTTPException(409,'이미 적용 확인 기록이 있습니다')
  c.execute('INSERT INTO change_applied(change_id,uid,evidence) VALUES(?,?,?)',(id,u['id'],evidence))
 return redirect('/workspace/change-schedule')
