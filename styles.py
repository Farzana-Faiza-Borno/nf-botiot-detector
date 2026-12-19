"""Global look of the app (dark theme, cards, landing-page grids)."""
import streamlit as st

CSS = """
.stApp{background:radial-gradient(1100px 600px at 85% -10%,rgba(56,189,248,.13),transparent 60%),
 radial-gradient(900px 520px at -10% 5%,rgba(168,85,247,.11),transparent 55%),#070d1a}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:#0a1222;border-right:1px solid rgba(148,163,184,.12)}
.block-container{max-width:1200px;padding-top:1.6rem;padding-bottom:3rem}
[data-testid="stMetric"]{background:rgba(255,255,255,.04);border:1px solid rgba(148,163,184,.16);
 border-radius:14px;padding:12px 16px}
.sec-title{font-size:1.5rem;font-weight:700;margin:2.4rem 0 .25rem;letter-spacing:-.01em}
.sec-sub{color:#94a3b8;margin:0 0 1rem}
.page-title{font-size:2rem;font-weight:800;letter-spacing:-.02em;margin:0}
.page-sub{color:#94a3b8;margin:.15rem 0 1.2rem}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:1.2rem}
.stat{background:linear-gradient(180deg,rgba(255,255,255,.055),rgba(255,255,255,.02));
 border:1px solid rgba(148,163,184,.16);border-radius:16px;padding:18px 20px}
.stat .v{font-size:2.1rem;font-weight:800;line-height:1.1;background:linear-gradient(90deg,#38bdf8,#a78bfa);
 -webkit-background-clip:text;background-clip:text;color:transparent}
.stat .l{font-weight:600;margin-top:4px}.stat .s{color:#94a3b8;font-size:.85rem;margin-top:2px}
.classes{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.cls{background:rgba(255,255,255,.035);border:1px solid rgba(148,163,184,.14);border-top:3px solid var(--c);
 border-radius:14px;padding:16px}
.cls .i{font-size:1.6rem}.cls .n{font-weight:700;margin:6px 0 4px;color:var(--c)}
.cls .d{color:#a8b5c9;font-size:.88rem;line-height:1.45}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.step{position:relative;background:rgba(255,255,255,.035);border:1px solid rgba(148,163,184,.14);
 border-radius:14px;padding:18px}
.step .num{width:28px;height:28px;border-radius:50%;background:#38bdf8;color:#04121f;font-weight:800;
 display:flex;align-items:center;justify-content:center;margin-bottom:10px}
.step .t{font-weight:700}.step .d{color:#a8b5c9;font-size:.88rem;margin-top:4px;line-height:1.45}
.step:not(:last-child)::after{content:"→";position:absolute;right:-16px;top:50%;transform:translateY(-50%);
 color:#38bdf8;font-size:1.3rem;z-index:2}
.foot{color:#64748b;font-size:.82rem;margin-top:2.5rem;text-align:center}
@media(max-width:900px){.stats,.steps{grid-template-columns:repeat(2,1fr)}.classes{grid-template-columns:repeat(2,1fr)}
 .step::after{display:none}}
"""




def inject_css():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
