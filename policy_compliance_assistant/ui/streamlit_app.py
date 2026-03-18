import streamlit as st
import requests
import html
import re

API_URL = "http://localhost:8000/compliance/check"

st.set_page_config(
    page_title="ComplianceAI",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CUSTOM CSS ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

/* Global tokens */
:root { --bg:#0b0d13; --s1:#13161f; --s2:#191d2b; --bd:#252b3c; --bd2:#36405a; --gold:#c9922a; --goldt:#e8b84b; --tx:#e4e2db; --tx2:#8c93ad; --tx3:#454d68; --green:#2dd4a0; --red:#f47070; --blue:#5da8f5; --amber:#f5b942; --ui:'Inter',system-ui,sans-serif; --ser:'Playfair Display',Georgia,serif; --mo:'JetBrains Mono',monospace; }

/* Hide Streamlit chrome */
[data-testid="stHeader"], [data-testid="stToolbar"], footer, #MainMenu { display: none !important; }

/* Full height layout */
[data-testid="stAppViewContainer"] { display: flex !important; flex-direction: column !important; height: 100vh !important; overflow: hidden !important; }
[data-testid="stMainBlockContainer"] { flex:1 !important; display:flex !important; flex-direction:column !important; min-height:0 !important; padding:0 !important; overflow:hidden !important; }

/* Topbar */
.topbar { flex-shrink:0; display:flex; align-items:center; justify-content:space-between; padding:0 36px; height:60px; background:var(--s1); border-bottom:1px solid var(--bd); }
.tb-l { display:flex; align-items:center; gap:13px; }
.tb-ic { width:36px;height:36px;background:linear-gradient(135deg,var(--gold),var(--goldt)); border-radius:9px; display:flex; align-items:center; justify-content:center; font-size:18px; box-shadow:0 2px 10px rgba(0,0,0,.5);}
.tb-name { font-family:var(--ser); font-size:18px; color:var(--tx);}
.tb-sub { font-size:10px; letter-spacing:.12em; text-transform:uppercase; color:var(--tx3); margin-top:2px;}
.tb-badge { font-family:var(--mo); font-size:11px; color:var(--goldt); background:rgba(201,146,42,.13); border:1px solid rgba(201,146,42,.35); padding:4px 13px; border-radius:20px; letter-spacing:.03em;}

/* Chat area */
.chat-area { flex:1; min-height:0; overflow-y:auto; padding:28px 0 16px; display:flex; flex-direction:column; scrollbar-width:thin; scrollbar-color:var(--bd) transparent; }
.chat-area::-webkit-scrollbar { width:5px; }
.chat-area::-webkit-scrollbar-thumb { background:var(--bd); border-radius:3px; }
.chat-body { flex:1; display:flex; flex-direction:column; gap:22px; max-width:820px; margin:0 auto; padding:0 28px; }

/* Input bar */
.input-section { flex-shrink:0; background:var(--bg); border-top:1px solid var(--bd); padding:14px 0 18px; }
.input-inner { display:flex; align-items:center; gap:10px; max-width:820px; margin:0 auto; padding:0 28px; background:var(--s1); border:1.5px solid var(--bd2); border-radius:14px; min-height:56px; }
.input-inner:focus-within { border-color:var(--gold); box-shadow:0 0 0 3px rgba(201,146,42,.13); }

/* Streamlit form input row */
div[data-testid="stForm"] { display:flex !important; flex:1 !important; gap:10px !important; min-width:0 !important; background:transparent !important; border:none !important; }
div[data-testid="stFormSubmitButton"] > button { background:linear-gradient(135deg,var(--gold),var(--goldt)) !important; color:#08090d !important; border:none !important; border-radius:10px !important; padding:0 22px !important; height:42px !important; font-family:var(--ui); font-weight:600; cursor:pointer; }
div[data-testid="stTextInput"] input { background:transparent !important; border:none !important; outline:none !important; color:var(--tx); font-family:var(--ui); font-size:15.5px; width:100%; height:54px; padding:0 12px; caret-color:var(--goldt); }

/* Message bubbles */
.msg { display:flex; align-items:flex-start; gap:12px; }
.msg.user { flex-direction:row-reverse; }
.bub { max-width:74%; padding:14px 18px; border-radius:14px; font-family:var(--ui); font-size:15px; line-height:1.72; color:var(--tx); word-break:break-word; white-space:pre-wrap; }
.bub.ai { background:var(--s1); border:1px solid var(--bd); border-top-left-radius:4px; }
.bub.usr { background:linear-gradient(145deg,#141d38,#1a2747); border:1px solid #263060; border-top-right-radius:4px; }

/* Empty state */
.empty { display:flex; flex-direction:column; align-items:center; padding:64px 0 32px; gap:14px; text-align:center; }
.e-icon { width:68px; height:68px; background:var(--s1); border:1px solid var(--bd); border-radius:18px; display:flex; align-items:center; justify-content:center; font-size:30px; margin-bottom:4px; }
.e-h { font-family:var(--ser); font-size:22px; color:var(--tx); }
.e-p { font-size:14.5px; color:var(--tx2); max-width:340px; line-height:1.65; }
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ──────────────────────────────────────────────
if "messages" not in st.session_state: st.session_state.messages = []
if "is_loading" not in st.session_state: st.session_state.is_loading = False
if "pending" not in st.session_state: st.session_state.pending = None
if "debug_mode" not in st.session_state: st.session_state.debug_mode = False

# ── CLEANER HELPERS ───────────────────────────────────────────
def clean(text: str) -> str:
    text = re.sub(r'<div[^>]*class=["\'][^"\']*meta[^"\']*["\'][^>]*>.*?</div>',
                  '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

STATUS_CLASS = {
    "COMPLIANT":"p-ok", "NON-COMPLIANT":"p-no", "PENDING":"p-wrn"
}
def make_pill(status: str) -> str:
    return f'<span class="pill {STATUS_CLASS.get(status.upper(),"p-inf")}">{html.escape(status)}</span>'

def render_ai(d: dict, show_trace: bool, idx: int):
    answer = clean(str(d.get("answer","")))
    citations = d.get("citations",[])
    status = d.get("status","UNKNOWN")
    trace = d.get("reasoning_trace",[])
    conf = d.get("confidence_score")
    safe = html.escape(answer).replace("\n","<br>")
    cites = "".join(f'<span class="cite">📄 {html.escape(str(c))}</span>' for c in citations)
    conf_h = f'<span class="conf">confidence {float(conf):.0%}</span>' if conf is not None else ""
    meta = f'<div class="meta">{make_pill(status)}{cites}{conf_h}</div>' if (status or citations or conf_h) else ""
    st.markdown(f'<div class="msg ai"><div class="av ai">⚖</div><div class="bub ai">{safe}{meta}</div></div>', unsafe_allow_html=True)
    if show_trace and trace:
        with st.expander("🔍 Reasoning trace"):
            for line in trace:
                st.markdown(f"<div style='font-family:JetBrains Mono,monospace;font-size:12.5px;color:#8c93ad;padding:4px 0;border-bottom:1px solid #252b3c;line-height:1.55'>› {html.escape(str(line))}</div>", unsafe_allow_html=True)

# ── FIRE API IF PENDING ─────────────────────────────────────
if st.session_state.is_loading and st.session_state.pending:
    with st.spinner("Analysing policy documents…"):
        try:
            r = requests.post(API_URL, json={"query": st.session_state.pending, "debug": st.session_state.debug_mode}, timeout=60)
            data = r.json()
        except Exception as e:
            data = {"answer": f"API unreachable:\n{e}", "citations": [], "status": "ERROR", "reasoning_trace": []}
    st.session_state.messages.append({"role":"assistant","content":data,"show_trace":st.session_state.debug_mode})
    st.session_state.is_loading = False
    st.session_state.pending = None
    st.rerun()

# ── TOPBAR ────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
  <div class="tb-l"><div class="tb-ic">⚖️</div><div><div class="tb-name">ComplianceAI</div><div class="tb-sub">Policy Intelligence Platform</div></div></div>
  <div class="tb-badge">LangGraph · GPT-4o</div>
</div>
""", unsafe_allow_html=True)

# ── CHAT AREA ─────────────────────────────────────────────
st.markdown('<div class="chat-area"><div class="chat-body">', unsafe_allow_html=True)

if not st.session_state.messages and not st.session_state.is_loading:
    st.markdown("""
<div class="empty">
  <div class="e-icon">⚖️</div>
  <div class="e-h">Ask about any policy</div>
  <div class="e-p">Query company compliance rules, data handling policies, HR guidelines, or any regulatory requirement.</div>
</div>
""", unsafe_allow_html=True)
else:
    for i, msg in enumerate(st.session_state.messages):
        if msg["role"] == "user":
            safe = html.escape(str(msg["content"])).replace("\n","<br>")
            st.markdown(f'<div class="msg user"><div class="av usr">U</div><div class="bub usr">{safe}</div></div>', unsafe_allow_html=True)
        else:
            render_ai(msg["content"], msg.get("show_trace", False), i)

st.markdown('</div></div>', unsafe_allow_html=True)

# ── INPUT BAR ─────────────────────────────────────────────
st.markdown('<div class="input-section"><div class="input-inner">', unsafe_allow_html=True)

col = st.columns([1])[0]
with col:
    st.session_state.debug_mode = st.checkbox("Debug", value=st.session_state.debug_mode, key="dbg")
    with st.form("qform", clear_on_submit=True):
        user_input = st.text_input("q", placeholder="Ask about a policy, rule, or compliance question…", label_visibility="collapsed", disabled=st.session_state.is_loading)
        submitted = st.form_submit_button("Send →", disabled=st.session_state.is_loading)

st.markdown("</div></div>", unsafe_allow_html=True)

# ── HANDLE SUBMIT ─────────────────────────────────────────
if submitted and user_input and user_input.strip():
    st.session_state.messages.append({"role":"user","content":user_input.strip()})
    st.session_state.pending = user_input.strip()
    st.session_state.is_loading = True
    st.rerun()