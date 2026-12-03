import os, tempfile, re
from pathlib import Path
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as tmp:
 os.environ['NSA_DB'] = str(Path(tmp)/'demo.db')
 from app import app
 from changes import local_day
 for weight in ('regular','bold'):
  url=f'/workspace/assets/nsa-korean-{weight}.woff'
  font=TestClient(app).get(url)
  assert font.status_code==200 and font.headers['content-type']=='font/woff' and font.content[:4]==b'wOFF'
 print('PASS local fonts: regular and bold available before sign-in')
 def sign_in(uid):
  c=TestClient(app)
  assert c.post('/login',data={'uid':uid,'password':f'Demo-{uid}-2026!'}).status_code==200
  return c
 def post(c,path,**data):
  csrf=re.search('name="csrf" value="([^"]+)"',c.get('/workspace/home').text)[1]
  return c.post(path,data=dict(csrf=csrf,**data),follow_redirects=False)
 s,d,q,b=map(sign_in,['sales','director','qc','sales2'])
 for c in (s,d,q,b):
  home=c.get('/workspace/home')
  assert home.status_code==200 and 'v0.9.3' in home.text and 'class="home-quick"' in home.text
  assert '<details class="nav-fold">' in home.text and '<nav aria-label="업무 메뉴">' in home.text
  assert 'class="pulse-strip"' in home.text and 'class="home-recent"' in home.text
 assert '업체별 공급조건' not in q.get('/workspace/home').text
 assert '가상 고객 B' not in s.get('/workspace/conditions').text
 assert '가상 고객 A' not in b.get('/workspace/conditions').text
 assert 'DEMO-001' in s.get('/workspace/catalog?q=DEMO-001').text
 assert post(d,'/workspace/changes',customer=0,code='DEMO-001',field='규격',before_value='100 rxns',after_value='200 rxns',effective=local_day().isoformat(),evidence='가상 검수').status_code==303
 assert post(d,'/workspace/change-sharing/1',recipient='qc').status_code==303
 assert '<button>내용 확인</button>' in q.get('/workspace/change-sharing/1').text
 assert post(q,'/workspace/changes/1/read',return_detail='1').status_code==303
 after=q.get('/workspace/change-sharing/1').text
 assert '내용 확인 완료' in after and '<button>내용 확인</button>' not in after
 assert '공유 확인 1/1' in d.get('/workspace/change-schedule').text
 assert post(d,'/workspace/change-schedule/1/verify',evidence='가상 적용').status_code==303
 assert '가상 적용' in d.get('/workspace/change-schedule').text
 print('PASS UI093: role-specific shortcuts and navigation, search, share/read display, independent application confirmation')
