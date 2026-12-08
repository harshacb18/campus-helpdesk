import streamlit as st


CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@600;700&display=swap');

:root {
  --navy-950:#0a1025; --navy-900:#10182f; --navy-700:#273351;
  --blue:#5267e8; --blue-strong:#4056d6; --violet:#8b5cf6;
  --ink:#18213a; --muted:#697391; --line:#e7eaf1; --canvas:#f7f8fc;
  --white:#ffffff; --green:#168b6a; --amber:#bd7604; --red:#d34a55;
  --shadow-sm:0 1px 2px rgba(18,28,63,.04),0 6px 18px rgba(18,28,63,.04);
  --shadow-lg:0 18px 50px rgba(38,46,92,.10);
}

html, body, [class*="css"] { font-family:"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; color:var(--ink); }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background:var(--canvas)!important; color:var(--ink)!important; }
.stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown div,
[data-testid="stCaptionContainer"], .stCaption, .stTextInput label {
  color:var(--ink);
}
h1,h2,h3,h4,h5,h6,p,label { color:var(--ink); }
.block-container { max-width:1440px !important; padding:2.2rem 3rem 4rem 2.8rem !important; }
[data-testid="stSidebar"] { background:#fbfcff; border-right:1px solid var(--line); width:268px !important; }
[data-testid="stSidebar"] > div:first-child { padding:1.35rem 1.15rem; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap:.35rem; }
#MainMenu, footer, header { visibility:hidden; }

.brand { display:flex; align-items:center; gap:.78rem; margin:.15rem .25rem 1.65rem; }
.brand-mark { width:39px; height:39px; border-radius:12px; background:var(--navy-950); position:relative; display:flex; align-items:flex-end; justify-content:center; gap:3px; padding-bottom:10px; box-shadow:0 8px 20px rgba(16,24,47,.14); }
.brand-mark span { width:4px; border-radius:5px; background:#fff; display:block; transform-origin:bottom; }
.brand-mark span:nth-child(1){height:10px;opacity:.65}.brand-mark span:nth-child(2){height:17px}.brand-mark span:nth-child(3){height:13px;opacity:.82}
.brand-name { font-family:"Manrope",sans-serif; font-size:20px; line-height:1; font-weight:700; letter-spacing:-.6px; color:var(--navy-950); }
.brand-name span { color:var(--blue); }
.brand-subtitle { color:#929ab0; font-size:10.5px; margin-top:5px; text-transform:uppercase; letter-spacing:1.1px; }
.nav-label { color:#abb1c1; font-size:10px; font-weight:700; letter-spacing:1.25px; margin:.2rem .7rem .48rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] { display:none; }
[data-testid="stSidebar"] .stButton { margin:.06rem 0; }
[data-testid="stSidebar"] .stButton > button {
  height:43px!important;
  border:0!important;
  border-radius:9px!important;
  background:transparent!important;
  color:#69718a!important;
  justify-content:flex-start!important;
  padding:0 .78rem!important;
  font-size:13.5px!important;
  box-shadow:none!important;
}
[data-testid="stSidebar"] .stButton > button:hover {
  background:#f2f4fa!important;
  color:var(--navy-900)!important;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
  background:#eef1ff!important;
  color:#4056c9!important;
  border:1px solid rgba(82,103,232,.06)!important;
  box-shadow:inset 3px 0 0 var(--blue)!important;
}
.nav-item { width:100%; height:43px; border:0; border-radius:9px; background:transparent; color:#69718a; display:flex; align-items:center; gap:.72rem; padding:0 .78rem; margin:.08rem 0; font-size:13.5px; font-weight:550; text-align:left; cursor:pointer; transition:.18s ease; pointer-events:none; }
.nav-item svg { flex:none; } .nav-item:hover { background:#f2f4fa; color:var(--navy-900); }
.nav-item.active { background:#eef1ff; color:#4056c9; box-shadow:inset 0 0 0 1px rgba(82,103,232,.06); font-weight:700; }
.nav-item.active::before { content:""; width:3px; height:19px; border-radius:4px; background:var(--blue); position:absolute; left:-1.15rem; }
.sidebar-spacer { height:calc(100vh - 660px); min-height:80px; }
.system-card { border:1px solid var(--line); border-radius:11px; background:#fff; padding:.72rem .78rem; box-shadow:var(--shadow-sm); margin:.5rem 0; }
.system-row { display:flex; align-items:center; gap:.48rem; font-size:11.5px; font-weight:700; color:#4a556f; }
.status-dot { width:7px; height:7px; border-radius:50%; background:#23a87b; box-shadow:0 0 0 4px #e5f5ef; }
.system-meta { color:#9aa1b3; font-size:9.5px; margin:.42rem 0 0 15px; }
.profile-card { display:flex; align-items:center; padding:.72rem .35rem .2rem; border-top:1px solid var(--line); margin-top:.65rem; }
.avatar { width:34px; height:34px; border-radius:10px; background:linear-gradient(135deg,#1d2947,#5267e8); color:#fff; display:grid; place-items:center; font-size:10.5px; font-weight:700; }
.profile-copy { margin-left:.58rem; flex:1; }.profile-name{font-size:12px;font-weight:700}.profile-role{font-size:9.5px;color:#969db0;margin-top:2px}.profile-more{color:#aab0bd;font-size:10px}

.page-header { display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:1.65rem; }
.page-header h1 { font-family:"Manrope",sans-serif; color:var(--navy-950); font-size:29px; letter-spacing:-1.1px; margin:0; line-height:1.15; }
.page-header p { color:var(--muted); margin:.45rem 0 0; font-size:13.5px; }
.page-badge { color:#6a7288; background:#fff; border:1px solid var(--line); border-radius:999px; padding:.42rem .72rem; font-size:10.5px; font-weight:700; }

.hero { min-height:360px; border-radius:22px; overflow:hidden; position:relative; background:linear-gradient(135deg,#10182f 0%,#1a2751 65%,#29356f 100%); color:#fff; display:grid; grid-template-columns:1.08fr .92fr; box-shadow:var(--shadow-lg); margin-bottom:1.2rem; }
.hero-copy { padding:3.25rem 3.2rem; position:relative; z-index:2; }
.hero-kicker { display:inline-flex; align-items:center; gap:.45rem; color:#b9c3ff; font-size:10.5px; font-weight:700; letter-spacing:1.15px; text-transform:uppercase; margin-bottom:1rem; }
.hero-kicker::before { content:""; width:20px; height:1px; background:#7384ef; }
.hero h2 { font-family:"Manrope",sans-serif; font-size:44px; line-height:1.08; letter-spacing:-2.2px; max-width:590px; margin:0 0 1rem; }
.hero h2 span { color:#aeb9ff; }
.hero-subtitle { max-width:550px; color:#c7cddd; font-size:14.5px; line-height:1.72; margin:0 0 1.65rem; }
.hero-search { height:58px; max-width:610px; border-radius:13px; background:#fff; display:flex; align-items:center; padding:.45rem .48rem .45rem 1.1rem; box-shadow:0 18px 40px rgba(4,10,30,.22); }
.hero-search .search-symbol { color:#8790a7; display:flex; }.hero-search input{border:0;outline:0;flex:1;height:100%;padding:0 .8rem;color:var(--ink);font-size:13.5px}.hero-search input::placeholder{color:#a1a7b7}
.hero-search button { width:44px;height:44px;border:0;border-radius:9px;background:var(--blue);color:#fff;display:grid;place-items:center;cursor:pointer;transition:.2s }.hero-search button:hover{background:var(--blue-strong);transform:translateY(-1px)}
.hero-visual { position:relative; min-height:360px; }
.orb { position:absolute; width:270px;height:270px;right:55px;top:44px;border-radius:50%;border:1px solid rgba(172,184,255,.23);box-shadow:inset 0 0 70px rgba(135,151,255,.12),0 0 70px rgba(94,112,232,.12); }
.orb::before,.orb::after{content:"";position:absolute;border-radius:50%;border:1px solid rgba(203,210,255,.18)}.orb::before{inset:31px}.orb::after{inset:69px}
.orb-core { position:absolute;width:78px;height:78px;left:96px;top:96px;border-radius:24px;background:linear-gradient(135deg,#7d8fff,#a68cf6);transform:rotate(12deg);box-shadow:0 18px 45px rgba(108,125,236,.38);display:grid;place-items:center }
.orb-core::after{content:"";width:34px;height:34px;border:1px solid rgba(255,255,255,.72);border-radius:11px;transform:rotate(-12deg)}
.node { position:absolute;width:8px;height:8px;border-radius:50%;background:#aebaff;box-shadow:0 0 0 5px rgba(174,186,255,.08),0 0 18px #8999ff}.node.n1{right:16px;top:55px}.node.n2{right:318px;top:150px}.node.n3{right:90px;bottom:18px}.node.n4{right:265px;bottom:70px}

.section-heading { display:flex;justify-content:space-between;align-items:flex-end;margin:1.55rem 0 .72rem }.section-heading h3{font-family:"Manrope",sans-serif;font-size:17px;margin:0;letter-spacing:-.35px}.section-heading p{font-size:11.5px;color:#969daf;margin:.25rem 0 0}.section-link{border:0;background:transparent;color:var(--blue);font-size:11.5px;font-weight:700;display:flex;align-items:center;gap:.35rem}
.category-grid { display:grid;grid-template-columns:repeat(4,1fr);gap:.75rem }.category { border:1px solid var(--line);background:#fff;border-radius:14px;padding:1rem;min-height:112px;transition:.18s ease;box-shadow:var(--shadow-sm);cursor:pointer}.category:hover{transform:translateY(-3px);box-shadow:0 12px 28px rgba(38,46,92,.08);border-color:#d9dded}.category-icon{width:35px;height:35px;border-radius:10px;display:grid;place-items:center;margin-bottom:.7rem}.category h4{font-size:12.5px;margin:0 0 .25rem}.category p{font-size:10.5px;color:#929aad;margin:0}.category.blue .category-icon{background:#eef1ff;color:#5267e8}.category.violet .category-icon{background:#f4efff;color:#7659d8}.category.teal .category-icon{background:#eaf7f4;color:#168b6a}.category.amber .category-icon{background:#fff4df;color:#bd7604}
.category h4 { color:#18213a!important; }.category p { color:#667189!important; }.category { border:0!important; box-shadow:none!important; min-height:92px!important; padding:.15rem!important; background:transparent!important; }
[data-testid="stVerticalBlockBorderWrapper"] { background:#fff!important; border:1px solid var(--line)!important; border-radius:14px!important; box-shadow:var(--shadow-sm)!important; }

.metric-grid { display:grid;grid-template-columns:repeat(4,1fr);gap:.75rem;margin-bottom:.2rem}.metric-card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:1rem 1.05rem;box-shadow:var(--shadow-sm)}.metric-top{display:flex;justify-content:space-between;align-items:center}.metric-label{font-size:10.5px;color:#8991a5;font-weight:600}.metric-icon{width:30px;height:30px;border-radius:9px;background:#f1f3f9;color:#64708d;display:grid;place-items:center}.metric-value{font-family:"Manrope",sans-serif;font-size:25px;letter-spacing:-1px;margin:.48rem 0 .15rem}.metric-change{font-size:9.5px;color:#7b8499}.metric-change strong{color:#168b6a}

.lower-grid { display:grid;grid-template-columns:1.65fr 1fr;gap:.75rem;margin-top:.75rem}.panel{background:#fff;border:1px solid var(--line);border-radius:14px;padding:1.05rem;box-shadow:var(--shadow-sm)}.panel-title{display:flex;justify-content:space-between;align-items:center;margin-bottom:.75rem}.panel-title h3{font-family:"Manrope",sans-serif;font-size:13.5px;margin:0}.panel-title span{font-size:9.5px;color:#9ba2b2}.activity-row{display:flex;align-items:center;padding:.72rem 0;border-top:1px solid #f0f2f6}.activity-row:first-child{border-top:0}.activity-mark{width:30px;height:30px;border-radius:9px;background:#f1f3fb;color:#6373bd;display:grid;place-items:center}.activity-copy{flex:1;margin-left:.68rem}.activity-copy strong{display:block;font-size:11.5px}.activity-copy span{font-size:9.5px;color:#969daf}.activity-time{font-size:9.5px;color:#adb3c1}

.chat-layout { display:grid;grid-template-columns:minmax(0,1fr) 310px;gap:.85rem;min-height:620px }.chat-workspace{background:#fff;border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow-sm);display:flex;flex-direction:column;overflow:hidden}.chat-top{height:58px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;padding:0 1.1rem}.chat-title{display:flex;align-items:center;gap:.55rem;font-size:12.5px;font-weight:700}.chat-title-icon{width:29px;height:29px;border-radius:9px;background:#eef1ff;color:#5267e8;display:grid;place-items:center}.chat-body{flex:1;padding:1.25rem 1.5rem;overflow:auto}.suggestion-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:.55rem;margin-top:1.1rem}.suggestion{border:1px solid var(--line);border-radius:10px;padding:.75rem;text-align:left;background:#fff;font-size:11px;color:#5d667d;cursor:pointer}.suggestion:hover{border-color:#ccd3ec;background:#fafbff}.suggestion strong{display:block;color:var(--ink);margin-bottom:.22rem}.chat-composer{border-top:1px solid var(--line);padding:.75rem 1rem}.composer-inner{border:1px solid #dde1ec;border-radius:12px;display:flex;align-items:flex-end;padding:.48rem .5rem .48rem .75rem;min-height:54px;box-shadow:0 3px 12px rgba(25,34,70,.03)}.composer-inner textarea{flex:1;border:0;outline:0;resize:none;font-size:12.5px;height:38px;padding:.55rem 0}.composer-action{width:38px;height:38px;border:0;border-radius:9px;background:var(--blue);color:#fff;display:grid;place-items:center}.composer-tools{display:flex;gap:.35rem;color:#9da4b5;margin-right:.35rem}.composer-tool{border:0;background:transparent;color:inherit;height:38px;width:28px;display:grid;place-items:center}.chat-evidence{background:#fff;border:1px solid var(--line);border-radius:16px;padding:.95rem;box-shadow:var(--shadow-sm)}.evidence-title{font-family:"Manrope",sans-serif;font-size:12.5px;font-weight:700;margin:.1rem 0 .75rem}.evidence-card{border:1px solid var(--line);border-radius:11px;padding:.75rem;margin:.55rem 0}.evidence-card-top{display:flex;justify-content:space-between}.document-name{font-size:10.5px;font-weight:700}.verified{color:#168b6a;font-size:9px;font-weight:700}.evidence-card p{font-size:10px;line-height:1.55;color:#747d92;margin:.55rem 0}.page-ref{font-size:9px;color:#9ba2b2}.status-chip{display:inline-flex;align-items:center;gap:.38rem;border-radius:999px;padding:.32rem .52rem;font-size:9.5px;font-weight:700}.status-chip span{width:6px;height:6px;border-radius:50%;background:currentColor}.status-chip.neutral{color:#747d92;background:#f1f3f7}.status-chip.success{color:#168b6a;background:#edf8f4}.status-chip.warning{color:#bd7604;background:#fff5e5}.status-chip.danger{color:#d34a55;background:#fdeef0}

.workflow { border:1px solid var(--line);border-radius:16px;background:#fff;padding:1.15rem}.workflow-canvas{min-height:330px;position:relative;display:flex;align-items:center;justify-content:space-between;padding:1.2rem 2.5rem}.agent-node{width:210px;border:1px solid var(--line);border-radius:14px;background:#fff;padding:.9rem;box-shadow:var(--shadow-sm);z-index:2}.agent-node.active{border-color:#aeb8f1;box-shadow:0 12px 30px rgba(82,103,232,.11)}.agent-head{display:flex;align-items:center;gap:.55rem}.agent-id{width:34px;height:34px;border-radius:10px;background:#eef1ff;color:#5267e8;display:grid;place-items:center}.agent-node h4{font-size:11.5px;margin:0}.agent-node small{display:block;color:#9aa1b2;font-size:8.5px;margin-top:2px}.agent-node p{font-size:10px;line-height:1.5;color:#747d92;margin:.65rem 0}.node-summary{border-top:1px solid #f0f2f6;padding-top:.55rem;font-size:9px;color:#68718a}.workflow-line{flex:1;height:1px;background:linear-gradient(90deg,#ccd3ec,#aeb8e8);position:relative}.workflow-line::after{content:"";position:absolute;width:7px;height:7px;border-top:1.5px solid #5267e8;border-right:1.5px solid #5267e8;right:0;top:-4px;transform:rotate(45deg)}.agent-meta-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:.65rem;margin-top:.7rem}.agent-meta{background:#fafbfe;border:1px solid var(--line);border-radius:10px;padding:.65rem}.agent-meta span{display:block;color:#9aa1b2;font-size:8.5px}.agent-meta strong{display:block;font-size:10.5px;margin-top:.25rem}

.approval-layout{display:grid;grid-template-columns:320px minmax(0,1fr);gap:.75rem}.case-list,.case-detail{background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow-sm)}.case-list{padding:.65rem}.case-item{border:1px solid transparent;border-radius:10px;padding:.75rem;margin:.35rem 0}.case-item.active{border-color:#cfd5ef;background:#f7f8ff}.case-item h4{font-size:11.5px;margin:.35rem 0}.case-item p{font-size:9.5px;color:#8d94a5;margin:0}.case-detail{padding:1rem}.detail-grid{display:grid;grid-template-columns:1fr 1fr;gap:.75rem}.detail-section{border:1px solid var(--line);border-radius:11px;padding:.75rem}.detail-section h4{font-size:10.5px;margin:0 0 .55rem}.detail-section p{font-size:10.5px;line-height:1.65;color:#69718a}.action-row{display:flex;gap:.5rem;margin-top:.75rem}.primary-btn,.secondary-btn,.danger-btn{border-radius:9px;height:38px;padding:0 .78rem;font-size:10.5px;font-weight:700;border:1px solid transparent}.primary-btn{background:var(--blue);color:#fff}.secondary-btn{background:#fff;border-color:var(--line);color:#60697f}.danger-btn{background:#fff;border-color:#f1ccd0;color:#c04450}

.document-toolbar{display:flex;gap:.55rem;margin-bottom:.75rem}.search-field{height:42px;border:1px solid var(--line);border-radius:10px;background:#fff;display:flex;align-items:center;padding:0 .75rem;flex:1}.search-field input{border:0;outline:0;flex:1;font-size:11.5px;margin-left:.5rem}.filter-btn{height:42px;border:1px solid var(--line);border-radius:10px;background:#fff;color:#69718a;padding:0 .75rem;font-size:10.5px}.upload-zone{border:1.5px dashed #cbd2e5;border-radius:14px;background:#fff;min-height:150px;display:grid;place-items:center;text-align:center;margin-bottom:.75rem}.upload-icon{width:42px;height:42px;border-radius:12px;background:#eef1ff;color:#5267e8;display:grid;place-items:center;margin:0 auto .55rem}.upload-zone h3{font-size:12.5px;margin:0}.upload-zone p{font-size:9.5px;color:#969daf;margin:.3rem 0}.document-table{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden}.document-head,.document-row{display:grid;grid-template-columns:2fr 1fr 1fr 1fr 40px;align-items:center;padding:.75rem 1rem}.document-head{background:#fafbfe;color:#9299aa;font-size:9px;font-weight:700;text-transform:uppercase}.document-row{border-top:1px solid #f0f2f6;font-size:10.5px}.document-name-cell{display:flex;align-items:center;gap:.65rem}.doc-icon{width:34px;height:34px;border-radius:9px;background:#fff1f1;color:#d0525b;display:grid;place-items:center}.doc-copy strong{display:block;font-size:11px}.doc-copy span{font-size:9px;color:#9aa1b2}

.empty-state{min-height:300px;display:grid;place-items:center;text-align:center;color:#8991a5}.empty-state-icon{width:52px;height:52px;border-radius:15px;background:#f0f2fa;color:#6976b5;display:grid;place-items:center;margin:0 auto .7rem}.empty-state h3{font-size:13px;color:var(--ink);margin:0}.empty-state p{font-size:10.5px}

[data-testid="stFileUploader"] { border:0!important }
[data-testid="stFileUploader"] section { border:0!important; background:transparent!important }
[data-testid="stFileUploader"] section > div:first-child { min-height:150px!important; }
div[data-baseweb="input"] { border-color:var(--line)!important; border-radius:9px!important }
.stButton > button { border-radius:9px!important; border:1px solid var(--line)!important; font-weight:700!important; height:38px!important; }
.stButton > button[kind="primary"] { background:var(--blue)!important; border-color:var(--blue)!important; }
.stTabs [data-baseweb="tab-list"] { gap:1.2rem; }.stTabs [data-baseweb="tab"] { font-size:11.5px!important }
.stButton > button {
  background:#fff!important;
  color:#273351!important;
  border:1px solid #dde2ed!important;
  box-shadow:0 1px 2px rgba(18,28,63,.03)!important;
}
.stButton > button:hover {
  background:#f7f8fc!important;
  color:#4056d6!important;
  border-color:#cbd3e8!important;
}
.stButton > button[kind="primary"] {
  background:#5267e8!important;
  color:#fff!important;
  border-color:#5267e8!important;
}
.stTextInput input, .stTextArea textarea {
  background:#fff!important;
  color:#18213a!important;
  -webkit-text-fill-color:#18213a!important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder {
  color:#929bb0!important;
  -webkit-text-fill-color:#929bb0!important;
}
.section-heading h3, .panel-title h3, .page-header h1, .metric-value,
.document-name, .profile-name, .chat-title, .agent-node h4, .case-item h4 {
  color:#10182f!important;
}
.section-heading p, .panel-title span, .metric-label, .metric-change,
.activity-copy span, .activity-time, .profile-role, .evidence-card p,
.node-summary, .agent-node p, .detail-section p {
  color:#667189!important;
}
.hero h2 { color:#fff!important; }
.hero-subtitle { color:#d7dcf0!important; }

@media (max-width:1100px){.hero{grid-template-columns:1fr}.hero-visual{display:none}.chat-layout{grid-template-columns:1fr}.chat-evidence{display:none}.category-grid{grid-template-columns:repeat(2,1fr)}.metric-grid{grid-template-columns:repeat(2,1fr)}.approval-layout{grid-template-columns:1fr}.case-list{display:flex;overflow:auto}.case-item{min-width:220px}.workflow-canvas{padding:1rem}.agent-node{width:180px}}
@media (max-width:760px){.block-container{padding:1.25rem 1rem 3rem!important}.hero-copy{padding:2rem 1.35rem}.hero h2{font-size:34px}.category-grid,.metric-grid,.lower-grid,.detail-grid,.agent-meta-grid{grid-template-columns:1fr}.workflow-canvas{display:grid;gap:.7rem}.workflow-line{width:1px;height:28px}.document-head{display:none}.document-row{grid-template-columns:2fr 1fr 40px}.document-row>*:nth-child(3){display:none}}
"""


def inject_styles() -> None:
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
