"""Look and feel only. No logic lives here."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Nunito:wght@400;600;700&display=swap');

:root{
  --ink:#2F3E46; --sage:#6B8F83; --sage-d:#557a6e; --mist:#E8EFE9;
  --lav:#B8A9D9; --peach:#F2D4C2; --cream:#F4F1EA;
  --glass:rgba(255,255,255,.62); --shadow:0 10px 30px rgba(70,95,90,.12);
}
html, body, [class*="st-"], button, input { font-family:'Nunito',sans-serif; }
h1,h2,h3,.hero-title { font-family:'Fraunces',serif !important; color:var(--ink); letter-spacing:-.01em; }

[data-testid="stAppViewContainer"]{
  background:
    radial-gradient(900px 500px at 8% -5%, rgba(184,169,217,.28), transparent 60%),
    radial-gradient(800px 500px at 100% 10%, rgba(242,212,194,.35), transparent 60%),
    linear-gradient(180deg,#F4F1EA 0%,#E8EFE9 100%);
}
[data-testid="stHeader"]{ background:transparent; }
.block-container{ max-width:760px; padding-top:1.2rem; padding-bottom:4rem; }

/* hero */
.hero{ position:relative; height:210px; border-radius:28px; overflow:hidden;
  box-shadow:var(--shadow); margin-bottom:1.4rem; }
.hero svg{ position:absolute; inset:0; width:100%; height:100%; }
.hero-text{ position:relative; z-index:2; padding:34px 34px; color:#fff; }
.hero-title{ font-size:2.3rem; margin:0; color:#fff !important; text-shadow:0 2px 14px rgba(40,60,60,.25); }
.hero-sub{ margin:.3rem 0 0; font-size:1.02rem; opacity:.95; text-shadow:0 1px 8px rgba(40,60,60,.25); }
.float{ animation:float 9s ease-in-out infinite; }
.float.b{ animation-duration:12s; animation-delay:-3s; }
.float.c{ animation-duration:15s; animation-delay:-6s; }
@keyframes float{ 0%,100%{transform:translateY(0)} 50%{transform:translateY(-10px)} }
.glow{ animation:glow 6s ease-in-out infinite; }
@keyframes glow{ 0%,100%{opacity:.75} 50%{opacity:1} }

/* tabs as soft pills */
.stTabs [data-baseweb="tab-list"]{ gap:8px; background:var(--glass); padding:6px; border-radius:999px;
  width:fit-content; box-shadow:var(--shadow); backdrop-filter:blur(8px); }
.stTabs [data-baseweb="tab"]{ border-radius:999px; padding:8px 20px; height:auto; color:var(--ink); }
.stTabs [aria-selected="true"]{ background:var(--sage); color:#fff !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{ display:none; }

/* glass cards (st.container(border=True)) */
[data-testid="stVerticalBlockBorderWrapper"]{
  background:var(--glass); border:1px solid rgba(255,255,255,.7) !important; border-radius:24px !important;
  box-shadow:var(--shadow); backdrop-filter:blur(10px); padding:.6rem .8rem;
}
.chip{ display:inline-block; padding:4px 14px; border-radius:999px; background:var(--mist);
  color:var(--sage-d); font-weight:700; font-size:.8rem; letter-spacing:.04em; text-transform:uppercase; }
.chip.lav{ background:#ECE7F7; color:#6d5fa0; }
.q{ font-family:'Fraunces',serif; font-size:1.5rem; line-height:1.35; margin:.9rem 0 .4rem; color:var(--ink); }
.quote{ font-size:.9rem; color:#6b7b80; font-style:italic; border-left:3px solid var(--lav); padding-left:12px; margin-top:.6rem; }

/* buttons */
.stButton>button, [data-testid="stBaseButton-secondary"]{
  border-radius:999px; border:1px solid rgba(107,143,131,.35); background:#fff; color:var(--ink);
  padding:.5rem 1.4rem; font-weight:700; transition:transform .15s, box-shadow .15s, background .15s; }
.stButton>button:hover{ transform:translateY(-2px); box-shadow:0 8px 20px rgba(107,143,131,.25);
  border-color:var(--sage); color:var(--sage-d); }
.stButton>button:active{ transform:translateY(0); }

/* radio options as cards */
div[role="radiogroup"]{ gap:10px; }
div[role="radiogroup"] label{ background:#fff; border:1px solid rgba(107,143,131,.25); border-radius:16px;
  padding:12px 16px; transition:all .15s; }
div[role="radiogroup"] label:hover{ border-color:var(--sage); transform:translateX(3px); background:#F8FBF9; }

/* uploader */
[data-testid="stFileUploaderDropzone"]{ border:2px dashed rgba(107,143,131,.5); border-radius:22px;
  background:rgba(255,255,255,.5); transition:background .2s; }
[data-testid="stFileUploaderDropzone"]:hover{ background:rgba(255,255,255,.8); }

/* alerts softer */
[data-testid="stAlert"]{ border-radius:16px; border:none; }

@media (prefers-reduced-motion: reduce){ .float,.glow{ animation:none; } }
@media (max-width:600px){ .hero{height:180px} .hero-title{font-size:1.8rem} .hero-text{padding:24px} }
</style>
"""

HERO = """
<div class="hero">
  <svg viewBox="0 0 800 210" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#9DB8D6"/><stop offset=".55" stop-color="#B8A9D9"/><stop offset="1" stop-color="#F2D4C2"/>
      </linearGradient>
      <radialGradient id="moon"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="800" height="210" fill="url(#sky)"/>
    <circle class="glow" cx="650" cy="62" r="70" fill="url(#moon)"/>
    <circle cx="650" cy="62" r="26" fill="#FFF8EE"/>
    <circle class="float" cx="520" cy="48" r="5" fill="#fff" opacity=".7"/>
    <circle class="float b" cx="590" cy="120" r="3.5" fill="#fff" opacity=".6"/>
    <circle class="float c" cx="440" cy="90" r="4" fill="#fff" opacity=".55"/>
    <circle class="float b" cx="740" cy="130" r="4.5" fill="#fff" opacity=".6"/>
    <path d="M0 150 C120 110 240 170 380 140 C520 110 640 160 800 125 L800 210 L0 210Z" fill="#A9C4B8" opacity=".85"/>
    <path d="M0 175 C140 145 260 195 400 168 C540 140 660 190 800 160 L800 210 L0 210Z" fill="#7FA597"/>
    <path d="M0 195 C160 175 300 210 460 192 C600 178 700 205 800 188 L800 210 L0 210Z" fill="#5E8A7B"/>
  </svg>
  <div class="hero-text">
    <p class="hero-title">StudyAgent</p>
    <p class="hero-sub">Calm notes. Sharper memory.</p>
  </div>
</div>
"""


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(HERO, unsafe_allow_html=True)


def chip(text: str, lavender: bool = False) -> str:
    return f'<span class="chip{" lav" if lavender else ""}">{text}</span>'


def question(text: str) -> str:
    return f'<div class="q">{text}</div>'


def quote(text: str) -> str:
    return f'<div class="quote">{text}</div>'
