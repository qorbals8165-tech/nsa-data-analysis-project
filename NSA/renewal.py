from html import escape
CSS='''
:root{color-scheme:light;--nav:#172b43;--ink:#172b43;--muted:#65758b;--line:#dce4ed;--accent:#245eab}*{box-sizing:border-box}body{font:14px/1.6 "Malgun Gothic",system-ui,sans-serif;background:#f4f6fa;color:var(--ink);margin:0}header{width:244px;background:var(--nav);padding:24px 16px;position:fixed;inset:0 auto 0 0;overflow:auto;color:#e7eef8}header b{font-size:21px;letter-spacing:.5px}header a{display:block;color:#e7eef8;padding:9px 12px;margin:3px 0;border-radius:7px;text-decoration:none}header a:hover,header a[aria-current=page]{background:#345477;color:white}header p{color:#c3d2e4;font-size:12px}main{margin:0 0 0 244px;padding:28px 32px;max-width:none;min-width:0}main>small{display:block;color:var(--muted);font-size:12px}h1{font-size:27px;letter-spacing:-1px;margin:12px 0 22px}h2{font-size:18px;margin:0 0 14px}section{background:white;border:1px solid var(--line);border-radius:12px;padding:22px;margin:14px 0;overflow:auto;box-shadow:none}a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}button,.primary{background:var(--accent);color:white;border:0;border-radius:7px;padding:10px 16px;font-weight:600;cursor:pointer;display:inline-block}button:hover,.primary:hover{background:#194981}input,select,textarea{font:inherit;border:1px solid #b9c8d9;border-radius:7px;padding:9px 11px;background:white;color:var(--ink);max-width:100%}input:focus,select:focus,textarea:focus,button:focus-visible,a:focus-visible{outline:2px solid #4489dc;outline-offset:2px}label{font-weight:600;display:block;margin:12px 0 3px}textarea{width:100%;min-height:90px}input[readonly]{background:#edf1f6}table{border-collapse:separate;border-spacing:0;width:100%;font-size:13px}th,td{padding:11px 12px;border-bottom:1px solid var(--line);text-align:left}th{background:#eaf0f7;color:#344963;white-space:nowrap;position:sticky;top:0;z-index:1}tr:hover td{background:#f5f8fc}pre{font:inherit;background:#f4f7fb;border-radius:8px;padding:14px;overflow-wrap:anywhere}.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:0 0 14px}.toolbar input{min-width:180px}.table-scroll{overflow:auto;max-height:65vh;border:1px solid var(--line);border-radius:8px}.tracking-table td{min-width:110px;max-width:260px;overflow-wrap:anywhere}.tracking-table th:nth-child(-n+2),.tracking-table td:nth-child(-n+2){position:sticky;background:#f0f4fa;z-index:2;min-width:110px;width:110px;max-width:110px;left:0}.tracking-table th:nth-child(2),.tracking-table td:nth-child(2){left:110px}.tracking-table th:nth-child(-n+2){z-index:3}.status{display:inline-block;padding:3px 8px;border-radius:6px;background:#e7eef8;color:#245eab;font-weight:600}.status.done{background:#e4f3eb;color:#17663c}.status.ship{background:#fff1d8;color:#855700}.metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.metric{background:white;border:1px solid var(--line);border-radius:12px;padding:20px}.metric strong{display:block;font-size:32px;color:var(--accent)}.nav-group{font-size:11px;color:#aebfd5;margin:20px 10px 5px}.login main{margin:8vh auto;max-width:460px}.login header{display:none}.login input{width:100%}.login button{width:100%;margin-top:18px}@media(max-width:760px){header{position:static;width:auto}header a{display:inline-block}main{margin:0;padding:16px}.metrics{grid-template-columns:1fr}.tracking-table th:nth-child(-n+2),.tracking-table td:nth-child(-n+2){position:static}}
'''
JS='''<script>document.addEventListener('DOMContentLoaded',()=>{for(const a of document.querySelectorAll('header a')){const u=new URL(a.getAttribute('href'),'http://nsa.invalid');if(u.pathname===location.pathname&&u.search===location.search)a.setAttribute('aria-current','page')}const t=document.querySelector('.tracking-table');if(t){const rows=[...t.querySelectorAll('tr')].slice(1),q=document.querySelector('#track-search'),s=document.querySelector('#track-status'),n=document.querySelector('#track-count');function filter(){let count=0;for(const r of rows){const show=r.textContent.toLowerCase().includes(q.value.toLowerCase())&&(!s.value||r.cells[0].textContent.trim()===s.value);r.hidden=!show;if(show)count++}n.textContent=count+' / '+rows.length+'건'}q.addEventListener('input',filter);s.addEventListener('change',filter);filter()} });</script>'''
CSS += """.edit-group{border:1px solid var(--line);border-radius:10px;margin:20px 0;padding:16px}.edit-group legend{font-weight:700;padding:0 8px}.field-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px 18px}.field input,.field textarea{width:100%}.field:has(textarea){grid-column:1/-1}.save-bar{display:flex;align-items:center;gap:18px;justify-content:flex-end;padding:12px;background:#edf3fa;border-radius:8px}.save-bar span{margin-right:auto;color:var(--muted)}.message{margin:12px 0;max-width:85%;padding:12px 16px;border:1px solid var(--line);border-radius:12px;background:#f4f6fa}.message.mine{margin-left:auto;background:#e7f0ff}.message-meta{font-size:12px;color:var(--muted)}.message-body{white-space:pre-wrap;overflow-wrap:anywhere;margin-top:6px}@media(max-width:900px){.field-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:500px){.field-grid{grid-template-columns:1fr}}"""
JS += """<script>document.addEventListener('DOMContentLoaded',()=>{const status=document.querySelector('#dirty-state');if(!status)return;const f=status.closest('form');let dirty=false;f.addEventListener('input',()=>{dirty=true;status.textContent='저장하지 않은 변경사항'});f.addEventListener('submit',()=>{dirty=false});window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=''}});});</script>"""
def apply(markup):
 return markup.replace('</style>',CSS+'</style>',1).replace('</main>',JS+'</main>',1)
CSS += '''.cell-edit{background:transparent;color:var(--ink);padding:4px;width:100%;text-align:left;font-weight:400;white-space:normal;overflow-wrap:anywhere}.cell-edit:hover{background:#e1edff}.tracking-table th{cursor:pointer}.mail-split{display:grid;grid-template-columns:minmax(220px,32%) minmax(0,1fr);gap:20px}.mail-list{border-right:1px solid var(--line);max-height:65vh;overflow:auto}.mail-row{display:block;padding:14px;border-bottom:1px solid var(--line)}.mail-row small{display:block;color:var(--muted)}.mail-row[aria-current=true]{background:#e7f0ff}.mail-preview pre{white-space:pre-wrap}@media(max-width:760px){.mail-split{grid-template-columns:1fr}}'''
JS += '''<script>document.addEventListener('DOMContentLoaded',()=>{const t=document.querySelector('.tracking-table');if(t){let dir=1;for(const [i,h] of [...t.rows[0].cells].entries()){h.tabIndex=0;function sort(){const rows=[...t.rows].slice(1);rows.sort((a,b)=>dir*a.cells[i].textContent.localeCompare(b.cells[i].textContent,'ko',{numeric:true}));for(const r of rows)t.tBodies[0].append(r);dir=-dir}h.addEventListener('click',sort);h.addEventListener('keydown',e=>{if(e.key==='Enter')sort()})}for(const b of t.querySelectorAll('.cell-edit'))b.addEventListener('click',()=>{const old=b.dataset.value, input=document.createElement('input');input.value=old;input.setAttribute('aria-label','셀 수정');b.replaceWith(input);input.focus();let busy=false;function cancel(){input.replaceWith(b)}input.addEventListener('keydown',async e=>{if(e.key==='Escape'&&!busy)cancel();if(e.key!=='Enter'||busy)return;e.preventDefault();busy=true;input.disabled=true;const status=document.querySelector('#cell-feedback');try{const r=await fetch('/workspace/cell/'+input.closest('tr').dataset.id,{method:'POST',body:new URLSearchParams({csrf:document.querySelector('main input[name=csrf]').value,field:input.closest('td').dataset.field,previous:old,value:input.value})});if(!r.ok)throw Error('저장 실패 ('+r.status+') · 새로고침 후 확인');const d=await r.json();b.dataset.value=d.value;b.textContent=d.value||'—';status.textContent='저장 완료';cancel()}catch(e){status.textContent=e.message;busy=false;input.disabled=false;input.focus()}});input.addEventListener('blur',()=>{if(!busy)cancel()})})}const q=document.querySelector('#mail-search');if(q)q.addEventListener('input',()=>{for(const a of document.querySelectorAll('.mail-row'))a.hidden=!a.textContent.toLowerCase().includes(q.value.toLowerCase())})});</script>'''
CSS += '''.tracking-table th{position:sticky}.column-grip{position:absolute;right:0;top:0;bottom:0;width:8px;cursor:col-resize;touch-action:none;border-right:2px solid transparent}.column-grip:hover,.column-grip:focus{border-color:var(--accent)}'''
JS += '''<script>document.addEventListener('DOMContentLoaded',()=>{const t=document.querySelector('.tracking-table');if(!t)return;for(const [i,h] of [...t.rows[0].cells].entries()){if(i<2)continue;const g=document.createElement('span');g.className='column-grip';g.tabIndex=0;g.setAttribute('role','separator');g.setAttribute('aria-label',h.textContent+' 열 너비');g.setAttribute('aria-orientation','vertical');h.append(g);function resize(w){w=Math.max(90,Math.min(600,w));for(const r of t.rows){const c=r.cells[i];c.style.width=w+'px';c.style.minWidth=w+'px';c.style.maxWidth=w+'px'}}g.addEventListener('click',e=>e.stopPropagation());g.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();e.stopPropagation();resize(h.offsetWidth+(e.key==='ArrowRight'?20:-20))}});g.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();const x=e.clientX,w=h.offsetWidth;g.setPointerCapture(e.pointerId);g.onpointermove=m=>resize(w+m.clientX-x);g.onpointerup=g.onpointercancel=()=>{g.onpointermove=null}})}});</script>'''

CSS += """.nav-group{font-size:11px;color:#b3c5db;margin:17px 12px 4px;font-weight:700;letter-spacing:.04em}.nav-version{display:block;color:#b3c5db;margin:2px 0 12px}header a{padding:6px 12px;margin:1px 0}section p{overflow-wrap:anywhere}td{overflow-wrap:anywhere}form select{max-width:100%}header #nsa-count{position:sticky;bottom:0;background:var(--nav);padding:8px 4px;margin:0} """

# v0.9.1 visual refinements for the authenticated workspace.
CSS += '''
:root{--nav:#14283c;--ink:#142a40;--muted:#526579;--line:#d9e3ec;--accent:#155b71}
body:has(.work-nav){background:#f3f6fa}
.work-nav{width:240px;padding:19px 13px 12px;scrollbar-width:thin}
.work-nav .nav-brand{display:flex;align-items:center;gap:10px;padding:0 7px 17px;border-bottom:1px solid #385066;margin-bottom:9px}
.work-nav .nav-brand b{font-size:17px;letter-spacing:.055em;line-height:1.2}
.work-nav .brand-mark{width:34px;height:34px;display:grid;place-items:center;background:#2b6573;color:#fff;border-radius:9px;font-size:16px;font-weight:800;flex:none}
.work-nav .nav-version{margin:3px 0 0;color:#bdccdb;font-size:11px}
.work-nav .nav-group{margin:9px 8px 3px;color:#afc4d7;font-size:11px;letter-spacing:.04em}
.work-nav a{margin:1px 0;padding:6px 10px;line-height:1.45;border-radius:7px;font-size:13px}
.work-nav a:hover,.work-nav a[aria-current=page]{text-decoration:none;background:#28576b;color:white}
.work-nav a[aria-current=page]{box-shadow:inset 3px 0 #65d2d0;font-weight:700}
.work-nav .nav-fold{border-top:1px solid #33495e;margin-top:5px;padding-top:3px}
.work-nav .nav-fold summary{cursor:pointer;font-weight:650;color:#d3e2ee;padding:4px 2px}
.work-nav .nav-fold summary:hover{color:#fff}
.work-nav .nav-fold a{padding-left:22px}
.work-nav .nav-account{margin:16px 0 4px;border-top:1px solid #385066;padding:7px 7px 0;display:flex;align-items:center;justify-content:space-between;gap:5px}
.work-nav .nav-account p{margin:0}
.work-nav .nav-account button{font-size:11px;padding:5px 7px;background:#28465d}
.work-nav #nsa-count{color:#afc4d7;font-size:11px;line-height:1.55}
body:has(.work-nav) main{margin-left:240px;padding:27px clamp(17px,3vw,44px);max-width:1440px}
body:has(.work-nav) main>small{display:inline-block;background:#e8edf3;color:#455870;padding:3px 9px;border-radius:5px;font-size:11px}
body:has(.work-nav) h1{font-size:clamp(22px,2.25vw,30px);margin:11px 0 17px}
body:has(.work-nav) h2{font-size:17px;line-height:1.45}
body:has(.work-nav) section{border-radius:11px;padding:19px;margin:12px 0}
body:has(.work-nav) th{background:#eef3f7;color:#34495d}
body:has(.work-nav) th,body:has(.work-nav) td{padding:10px 11px}
body:has(.work-nav) .metrics{grid-template-columns:repeat(auto-fit,minmax(min(100%,145px),1fr));gap:10px}
body:has(.work-nav) .metric{padding:13px 15px;font-size:13px;font-weight:600}
body:has(.work-nav) .metric strong{font-size:26px;color:var(--accent);line-height:1.25;margin-top:3px}
.home-secondary .metric{background:#f5f8fb}.section-link{display:inline-block;margin-top:12px;font-weight:650}
.quick-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:10px}
.quick-card{display:block;min-height:83px;position:relative;padding:13px 32px 13px 13px;border:1px solid var(--line);background:#f7fafc;border-radius:9px;color:var(--ink);text-decoration:none}
.quick-card:hover{background:#eef8f8;border-color:#82aeaf;text-decoration:none}
.quick-card strong{display:block;font-size:14px}
.quick-card small{display:block;margin-top:3px;color:var(--muted);line-height:1.4}
.quick-card span{position:absolute;inset:12px 11px auto auto;color:var(--accent);font-size:16px}
.read-confirmed small{color:var(--muted);margin-left:6px}
.work-nav summary:focus-visible{outline:2px solid #65d2d0;outline-offset:2px}
@media(max-width:760px){
 .work-nav{width:auto;padding:12px 14px}
 .work-nav .nav-brand{padding-bottom:8px}
 .work-nav a{display:inline-block;padding:7px 9px}
 .work-nav .nav-core .nav-group{margin:7px 0 3px}
 .work-nav .nav-account{margin-top:8px}
 .work-nav #nsa-count{position:static}
 body:has(.work-nav) main{margin:0;padding:17px 13px}
 body:has(.work-nav) section{padding:14px}
}
'''
JS += '''<script>document.addEventListener('DOMContentLoaded',()=>{
 const nav=document.querySelector('.work-nav nav');if(!nav)return;
 const here=new URL(location.href), links=[...nav.querySelectorAll('a')];
 const score=a=>{const u=new URL(a.href);
  if(u.pathname===here.pathname&&u.search===here.search)return 10000+u.pathname.length;
  if(u.search)return -1;
  if(u.pathname===here.pathname)return 5000+u.pathname.length;
  return u.pathname!=='/workspace'&&here.pathname.startsWith(u.pathname+'/')?u.pathname.length:-1;
 };
 let active=null, best=-1;
 for(const a of links){a.removeAttribute('aria-current');const n=score(a);if(n>best){active=a;best=n}}
 if(active){active.setAttribute('aria-current','page');const fold=active.closest('details');if(fold)fold.open=true}
});</script>'''

from visual092 import CSS as POLISHED_CSS
CSS += POLISHED_CSS

# Korean fonts served from the bundled application, not a CDN.
CSS += '''
@font-face{font-family:NSAKorean;src:url("/workspace/assets/nsa-korean-regular.woff") format("woff");font-style:normal;font-weight:400;font-display:swap}
@font-face{font-family:NSAKorean;src:url("/workspace/assets/nsa-korean-bold.woff") format("woff");font-style:normal;font-weight:700;font-display:swap}
:root{--nsa-font:NSAKorean,"Malgun Gothic","맑은 고딕","Segoe UI",sans-serif}
:is(body:has(.work-nav),.login body){font:15px/1.62 var(--nsa-font);letter-spacing:0}
body:has(.work-nav){--ink:#1b2435;--muted:#465873}
body:has(.work-nav) main>h1{letter-spacing:-.034em;font-weight:700;line-height:1.32}
body:has(.work-nav) h2{font-size:18px;letter-spacing:-.023em;font-weight:700}
body:has(.work-nav) th{font-size:13px;color:#354761}
body:has(.work-nav) td{font-size:14px;line-height:1.55}
body:has(.work-nav) main>small,.home-panel-head p{font-size:12px;color:#465873}
.home-lead{font-size:14px;color:#435775}
.work-nav a{font-size:14px;line-height:1.48;gap:9px}
.work-nav a[aria-current=page],.work-nav .nav-brand b{font-weight:700}
.work-nav .nav-group{font-size:11px;color:#526480}
.work-nav .nav-fold summary{font-size:13px;color:#435773}
.work-nav .nav-account p,.work-nav .nav-version{font-size:11px}
.work-nav #nsa-count{font-size:11px}
.quick-card strong{font-size:14px;letter-spacing:-.012em}
.quick-card small{font-size:12px;color:#495d79}
.pulse-item dt{font-size:13px;color:#435474}
body:has(.work-nav) input,body:has(.work-nav) select,body:has(.work-nav) textarea,body:has(.work-nav) button{font-family:var(--nsa-font)}
'''
