from academic import *

def stage(x):
 return '완결' if x['delivered'] else '배송확인' if x['shipped'] else '진행중' if x['ordered'] else '견적 진행'

def table(headers, rows):
 return '<div class="table-scroll"><table><tr>'+''.join(f'<th>{esc(h)}</th>' for h in headers)+'</tr>'+(''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows) or f'<tr><td colspan="{len(headers)}">기록 없음</td></tr>')+'</table></div>'

def link(path,label): return f'<a href="{path}">{esc(label)}</a>'

@app.get('/workspace/customers')
def customer_index(r:Request,q:str=''):
 with db() as c:
  u=user(r,c); sales_only(u); rows=[]
  for a in companies(c,u):
   if q.casefold() not in (a['name']+' '+(a['uid'] or '')).casefold(): continue
   rows.append([link(f'/workspace/customers/{a["id"]}',a['name']),esc(a['uid']),str(c.execute("SELECT count(*) FROM tracking WHERE customer=? AND coalesce(delivered,'')=''",(a['id'],)).fetchone()[0])])
  return render(u,'담당 업체',f'<section><form class="toolbar"><input name="q" value="{esc(q)}" placeholder="업체명 또는 담당자"><button>검색</button></form>'+table(['업체명','담당자','미완결 업무'],rows)+'</section>')

@app.get('/workspace/customers/{cid}')
def customer_detail(r:Request,cid:int):
 with db() as c:
  u=user(r,c); sales_only(u); scope(c,u,cid)
  a=next((a for a in companies(c,u) if a['id']==cid),None)
  if not a: raise HTTPException(404)
  b=f'<section><h2>{esc(a["name"])}</h2><p>담당자: {esc(a["uid"])}</p>{link("/workspace/customers","업체 목록")}</section>'
  ts=c.execute('SELECT * FROM tracking WHERE customer=? ORDER BY id DESC',(cid,)).fetchall()
  b+=f'<section><h2>제품별 공급조건</h2><a href="/workspace/changes?customer={cid}">업체별 변경 이력 및 등록</a> · <a href="/workspace/conditions?customer={cid}">현재·예정 공급조건 조회</a></section>'
  b+='<section><h2>ERP 진행 참고</h2>'+table(['상태','Cat.No.','제품','수량','비고'],[[link(f'/workspace/edit/{x["id"]}',stage(x)),esc(x['code']),esc(x['product']),esc(x['qty']),esc(x['remark'])] for x in ts])+'</section>'
  b+='<section><h2>업체 특이사항</h2>'+table(['등록일','작성자','내용'],[[esc(x[k]) for k in ('created','actor','body')] for x in c.execute('SELECT * FROM customer_notes WHERE customer=? ORDER BY id DESC',(cid,))])+f'<form method="post" action="/workspace/notes">{hidden(u)}<input type="hidden" name="customer" value="{cid}"><input type="hidden" name="return_customer" value="1"><label>특이사항 추가</label><textarea name="body" required maxlength="5000"></textarea><button>등록</button></form></section>'
  b+='<section><h2>협업 이력</h2>'+table(['제목','유형','상태','기한'],[[link(f'/workspace/comm/{x["id"]}',x['title']),esc(x['kind']),esc(x['state']),esc(x['due'])] for x in c.execute('SELECT * FROM comm WHERE customer=? ORDER BY id DESC',(cid,)) if allowed(c,u,x)])+link(f'/workspace/comm/new?customer={cid}','협업 요청 작성')+'</section>'
  b+='<section><h2>고객 협의 이력</h2>'+table(['단계','내용','담당자','적용일'],[[esc(x[k]) for k in ('stage','body','contact','effective')] for x in c.execute('SELECT * FROM agreements_log WHERE customer=? ORDER BY id DESC',(cid,))])+link(f'/workspace/agreements?customer={cid}','협의 기록 관리')+'</section>'
  return render(u,'업체 통합 상세',b)

@app.get('/workspace/director')
def director_overview(r:Request):
 with db() as c:
  u=user(r,c)
  if u['team']!='본부장': raise HTTPException(403)
  today=date.today().isoformat(); rows=[]; totals=[0]*5
  for a in companies(c,u):
   cid=a['id']; ts=c.execute('SELECT * FROM tracking WHERE customer=?',(cid,)).fetchall(); cs=c.execute('SELECT * FROM comm WHERE customer=?',(cid,)).fetchall()
   counts=[sum(not x['delivered'] for x in ts),sum(x['state']!='종결' for x in cs),sum(x['state']!='종결' and bool(x['due']) and x['due']<today for x in cs),c.execute('SELECT count(*) FROM handoffs JOIN tracking ON tracking.id=handoffs.tracking WHERE tracking.customer=? AND ack IS NULL',(cid,)).fetchone()[0],sum(bool(x['delivered']) for x in ts)]
   totals=[v+w for v,w in zip(totals,counts)]; rows.append([esc(a['uid']),link(f'/workspace/customers/{cid}',a['name']),*map(str,counts)])
  labels=['미완결 영업','미종결 협업','기한 초과 협업','미접수 발주','완결 영업']
  b='<div class="metrics">'+''.join(f'<div class="metric">{label}<strong>{n}</strong></div>' for label,n in zip(labels,totals))+'</div><section><h2>담당자·업체별 현황</h2>'+table(['담당자','업체',*labels],rows)+'</section><section><h2>기한 초과 협업</h2>'+table(['제목','기한','상태'],[[link(f'/workspace/comm/{x["id"]}',x['title']),esc(x['due']),esc(x['state'])] for x in c.execute("SELECT * FROM comm WHERE state!='종결' AND due IS NOT NULL AND due!='' AND due<? ORDER BY due",(today,))])+'</section>'
  return render(u,'본부장 통합 현황',b)
