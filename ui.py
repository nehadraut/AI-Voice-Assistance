import streamlit as st

CSS = """<style>
.stApp {background:radial-gradient(circle at 50% 0%,#14213d,#05070f 60%);color:#e2e8f0}
[data-testid="stSidebar"] {background:#080d1a}
.stApp p,.stApp label,.stApp h1,.stApp h3 {color:#e2e8f0}
.stButton button,.stDownloadButton button {background:rgba(56,189,248,.08);color:#e0f2fe;
 border:1px solid rgba(56,189,248,.4);border-radius:12px;transition:.25s}
.stButton button:hover {box-shadow:0 0 18px #22d3ee;transform:translateY(-2px)}
[data-testid="stChatMessage"],[data-testid="stMetric"] {background:rgba(255,255,255,.05);
 border:1px solid rgba(255,255,255,.1);border-radius:16px;backdrop-filter:blur(10px);padding:12px}
.stage {display:flex;flex-direction:column;align-items:center;padding:16px}
.orb {width:150px;height:150px;border-radius:50%;position:relative;
 background:radial-gradient(circle at 35% 30%,#a5f3fc,#2563eb 45%,#6d28d9);
 box-shadow:0 0 55px #22d3ee;animation:breathe 4s ease-in-out infinite}
.listening {animation:breathe .9s infinite}
.thinking::after {content:"";position:absolute;inset:-14px;border-radius:50%;
 border:3px dashed #c084fc;animation:spin 3s linear infinite}
.speaking {animation:breathe .5s infinite;box-shadow:0 0 80px #a855f7}
.error {background:#b91c1c;box-shadow:0 0 55px #ef4444}
.bars {display:flex;gap:5px;height:34px;align-items:center;margin-top:18px}
.bars i {width:5px;height:6px;border-radius:4px;background:#22d3ee}
.listening+.bars i,.speaking+.bars i {animation:wave .8s ease-in-out infinite}
.bars i:nth-child(2n) {animation-delay:.2s!important}
.bars i:nth-child(3n) {animation-delay:.4s!important}
@keyframes breathe {50% {transform:scale(1.08)}}
@keyframes spin {to {transform:rotate(360deg)}}
@keyframes wave {50% {height:32px}}
</style>"""


def orb(box, state):
    """Draw the animated orb: idle, listening, thinking, speaking or error."""
    box.markdown(
        f'<div class="stage"><div class="orb {state}"></div>'
        f'<div class="bars">{"<i></i>" * 9}</div><p>{state.upper()}</p></div>',
        unsafe_allow_html=True
    )