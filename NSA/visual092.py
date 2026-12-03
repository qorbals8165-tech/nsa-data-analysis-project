# Static interface assets only. No remote fonts, libraries or requests.
ICONS = {
 'home':'<path d="m3 10 9-7 9 7v9a2 2 0 0 1-2 2h-4v-7H9v7H5a2 2 0 0 1-2-2z"/>',
 'search':'<circle cx="11" cy="11" r="6"/><path d="m16 16 4 4"/>',
 'condition':'<path d="M5 3h14v18l-3-2-4 2-4-2-3 2zM8 8h8m-8 4h8"/>',
 'change':'<path d="M4 7h15m-4-4 4 4-4 4m5 6H5m4-4-4 4 4 4"/>',
 'share':'<path d="M4 6h16v12H4zM4 7l8 6 8-6"/>',
 'calendar':'<rect x="4" y="5" width="16" height="16" rx="2"/><path d="M8 3v4m8-4v4M4 10h16m-12 5h2m4 0h2"/>',
 'arrow':'<path d="M5 12h14m-6-6 6 6-6 6"/>',
 'fallback':'<rect x="5" y="5" width="14" height="14" rx="3"/><path d="M9 12h6"/>',
}
NAV_ICONS = dict(zip(
 ('/workspace/home','/workspace/catalog','/workspace/conditions','/workspace/changes','/workspace/change-sharing','/workspace/change-schedule'),
 ('home','search','condition','change','share','calendar')
))
def icon(name):
 return f'<svg class="ui-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
CSS = '''
:root{--ink:#1b2435;--muted:#526278;--line:#e1e6ee;--accent:#3449a6;--nav:#fff}
body:has(.work-nav){background:#f7f8fc;font:14px/1.55 "Segoe UI","Malgun Gothic",system-ui,sans-serif}
.ui-icon{width:17px;height:17px;display:inline-block;flex:none;vertical-align:middle}
.work-nav{width:232px;background:#fff;color:var(--ink);border-right:1px solid #e4e8f0;padding:24px 14px;box-shadow:none}
.work-nav .nav-brand{gap:10px;padding:0 10px 19px;margin:0 0 13px;border-color:#edf0f5}
.work-nav .nav-brand b{display:block;color:#18233a;font-size:17px;font-weight:750;letter-spacing:-.045em;line-height:1.2}
.work-nav .brand-mark{background:#223664;color:#fff;border-radius:12px;width:36px;height:36px;font-weight:750;font-size:17px;box-shadow:0 3px 9px #22366422}
.work-nav .nav-version{color:#53647c;margin-top:4px;font-size:10px;letter-spacing:.015em}
.work-nav .nav-group{font-size:10px;letter-spacing:.035em;margin:14px 10px 5px;color:#617088;font-weight:700}
.work-nav a{display:flex;align-items:center;gap:9px;color:#425169;padding:7px 10px;border-radius:8px;min-height:34px}
.work-nav a:hover,.work-nav a[aria-current=page]{background:#eef1ff;color:#2d42a2;box-shadow:none}
.work-nav a[aria-current=page]{font-weight:730}
.work-nav a .ui-icon{width:16px;height:16px;color:#617296}
.work-nav a[aria-current=page] .ui-icon{color:#3449a6}
.work-nav .nav-fold{border:0;margin:4px 0;padding:0}
.work-nav .nav-fold:first-of-type{padding-top:11px;margin-top:12px;border-top:1px solid #edf0f5}
.work-nav .nav-fold summary{font-size:12px;color:#53627a;font-weight:650;padding:6px 0;margin:0 10px}
.work-nav .nav-fold summary:hover{color:#293e99}
.work-nav .nav-fold a{padding-left:19px}
.work-nav .nav-account{border-color:#edf0f5;margin:20px 0 0;padding:9px 8px 0}
.work-nav .nav-account p{color:#4d5b71}
.work-nav .nav-account button{background:#f1f3f8;color:#384b78;border:1px solid #e3e8f2}
.work-nav #nsa-count{color:#596780;line-height:1.5;font-size:10px;max-width:100%;padding-inline:8px}
body:has(.work-nav) main{margin-left:232px;max-width:1450px;padding:33px clamp(23px,3.25vw,55px) 42px}
body:has(.work-nav) main>small{color:#475a76;background:transparent;border:1px solid #e0e5ee;border-radius:999px;padding:2px 10px}
body:has(.work-nav) main>h1{font-size:clamp(28px,2.7vw,38px);letter-spacing:-.061em;line-height:1.25;margin:13px 0 20px}
body:has(.work-nav) h2{font-size:17px;font-weight:720;letter-spacing:-.035em}
body:has(.work-nav) section{background:#fff;border-radius:14px;border-color:#e2e7f0;padding:18px 21px}
body:has(.work-nav) th{background:#f3f5f9;color:#44546d;font-size:12px;font-weight:700}
body:has(.work-nav) td{font-size:13px;color:#263349}
body:has(.work-nav) tr:hover td{background:#f7f8fe}
body:has(.work-nav) input,body:has(.work-nav) select,body:has(.work-nav) textarea{border-color:#ccd5e5;border-radius:8px}
body:has(.work-nav) button,body:has(.work-nav) .primary{border-radius:8px}
.home-lead{color:#52637c;margin:-10px 0 20px;letter-spacing:-.012em}
.dash-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(285px,32%);gap:14px;align-items:start}
body:has(.work-nav) .dash-grid>section{margin:0;min-width:0}
body:has(.work-nav) .pulse-strip{grid-column:1/-1;background:linear-gradient(110deg,#ebefff 0%,#f3f5ff 62%,#f9faff 100%);border:1px solid #dfe5f7;padding:18px 20px}
.pulse-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:11px}
.pulse-head h2{margin:0}
.pulse-head span{font-size:10px;font-weight:750;color:#4b5ca1;letter-spacing:.12em}
.pulse-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));margin:0}
.pulse-item{padding:5px 13px;border-left:1px solid #dce2f2;min-width:0}
.pulse-item:first-child{border-left:0;padding-left:0}
.pulse-item dt{font-size:12px;color:#495974;font-weight:650}
.pulse-item dd{margin:2px 0 0;font-size:29px;letter-spacing:-.05em;font-weight:730;color:#23396b;line-height:1.15;font-variant-numeric:tabular-nums}
.home-quick{grid-column:2;grid-row:2;align-self:start}
.home-recent{grid-column:1;grid-row:2;min-height:196px}
body:has(.work-nav) .dash-grid>.home-recent{padding:0;overflow:auto}
.home-panel-head{padding:17px 20px 11px;min-width:240px}
.home-panel-head h2{margin:0 0 4px}
.home-panel-head p{margin:0;color:#5a6780;font-size:12px}
.home-recent table{min-width:480px}
body:has(.work-nav) .home-recent th,body:has(.work-nav) .home-recent td{padding-left:18px}
.home-recent td[colspan]{text-align:center;color:#63718a;padding:23px!important}
.home-recent .section-link{display:inline-flex;align-items:center;gap:6px;margin:0;padding:12px 19px;font-size:12px}
.home-quick h2{margin:0 0 5px}
.quick-grid{display:grid;grid-template-columns:1fr;gap:0}
.quick-card{display:grid;grid-template-columns:33px minmax(0,1fr) 15px;align-items:center;gap:9px;min-height:54px;padding:8px 2px;border:0;border-top:1px solid #edf0f5;border-radius:0;background:transparent}
.quick-card:first-child{border-top:0}
.quick-card:hover{background:#f5f6fe;border-color:#edf0f5;border-radius:7px}
.quick-card .quick-symbol{display:grid;place-items:center;width:31px;height:31px;border-radius:8px;background:#eef1fc;color:#4054a3;position:static;margin:0}
.quick-card .quick-symbol .ui-icon{width:16px;height:16px}
.quick-card .quick-copy{position:static;color:#263349;font-size:14px;min-width:0}
.quick-card strong{font-size:13px;letter-spacing:-.025em}
.quick-card small{font-size:11px;margin-top:1px}
.quick-card>.ui-icon{width:14px;height:14px;color:#607099}
.home-comm-link{display:inline-block;margin-top:10px;border-top:1px solid #edf0f5;padding-top:9px;width:100%;font-size:12px;font-weight:650}
@media(max-width:1060px){.dash-grid{grid-template-columns:minmax(0,1fr)}.home-quick,.home-recent{grid-column:auto;grid-row:auto}.home-recent{order:1}.quick-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 10px}.quick-card{border:0}}
@media(max-width:760px){.work-nav{width:auto;padding:13px 14px;border-right:0;border-bottom:1px solid #e4e8f0}.work-nav .nav-brand{padding-bottom:9px}.work-nav a{display:inline-flex;min-height:32px}.work-nav .nav-core .nav-group{margin:5px 0 3px}.work-nav .nav-fold:first-of-type{padding-top:3px;margin-top:5px}.work-nav .nav-account{margin-top:8px}body:has(.work-nav) main{margin-left:0;padding:19px 14px}.pulse-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.pulse-item:nth-child(4){border-left:0;padding-left:0}}
@media(max-width:400px){.quick-grid{grid-template-columns:1fr}.pulse-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.pulse-item:nth-child(odd){border-left:0;padding-left:0}.pulse-item:nth-child(even){border-left:1px solid #dce2f2;padding-left:13px}}
'''
