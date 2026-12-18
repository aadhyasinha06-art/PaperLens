import random
import streamlit as st

# 4.5s intro. The title is drawn as SVG text (not HTML letters), so no page CSS
# (style.css / themes.py / Streamlit) can shift or overlap the letters.
# Only transform / opacity / stroke are animated, so it stays smooth.
SPLASH_HTML = """
<style>
#plx-splash{position:fixed;top:0;left:0;width:100vw;height:100vh;z-index:999999;
display:flex;align-items:center;justify-content:center;margin:0;padding:0;overflow:hidden;
background:radial-gradient(circle at 50% 40%,#3B2FB5 0%,#1B2672 45%,#080B26 100%);
animation:plxOut .6s ease 3.9s forwards;}
@keyframes plxOut{to{opacity:0;visibility:hidden;transform:scale(1.06)}}
#plx-splash .plx-orb{position:absolute;border-radius:50%;opacity:.5;will-change:transform;
animation:plxFloat 4s ease-in-out infinite;}
#plx-splash .plx-o1{width:380px;height:380px;top:5%;left:8%;
background:radial-gradient(circle,rgba(124,58,237,.9),rgba(124,58,237,0) 70%);}
#plx-splash .plx-o2{width:340px;height:340px;bottom:5%;right:8%;animation-delay:-1.5s;
background:radial-gradient(circle,rgba(6,182,212,.85),rgba(6,182,212,0) 70%);}
#plx-splash .plx-o3{width:260px;height:260px;top:55%;left:55%;animation-delay:-3s;
background:radial-gradient(circle,rgba(236,72,153,.8),rgba(236,72,153,0) 70%);}
@keyframes plxFloat{0%,100%{transform:translate(0,0)}50%{transform:translate(24px,-30px)}}
#plx-splash .plx-dust{position:absolute;bottom:-12px;border-radius:50%;background:#fff;opacity:0;
animation:plxRise 3.4s linear infinite;}
@keyframes plxRise{0%{opacity:0;transform:translateY(0)}15%{opacity:.7}100%{opacity:0;transform:translateY(-105vh)}}
#plx-splash svg.plx-art{position:relative;width:min(720px,92vw);height:auto;display:block;overflow:visible;}
.plx-orbit{fill:none;stroke:rgba(255,255,255,.35);stroke-width:1.5;stroke-dasharray:4 9;
transform-box:fill-box;transform-origin:center;opacity:0;
animation:plxFadeIn .6s ease .5s forwards,plxSpin 8s linear .5s infinite;}
@keyframes plxSpin{to{transform:rotate(360deg)}}
@keyframes plxFadeIn{to{opacity:1}}
.plx-ring{fill:rgba(124,92,255,.15);stroke:#fff;stroke-width:6;stroke-linecap:round;
stroke-dasharray:300;stroke-dashoffset:300;animation:plxDraw 1.1s ease .3s forwards;}
.plx-handle{stroke:#06B6D4;stroke-width:9;stroke-linecap:round;
stroke-dasharray:50;stroke-dashoffset:50;animation:plxDraw .5s ease 1.3s forwards;}
.plx-dot{fill:#EC4899;opacity:0;animation:plxFadeIn .3s ease 1.5s forwards,plxPulse 1.1s ease-in-out 1.8s infinite;}
@keyframes plxDraw{to{stroke-dashoffset:0}}
@keyframes plxPulse{0%,100%{transform:scale(1)}50%{transform:scale(1.5)}}
.plx-dot{transform-box:fill-box;transform-origin:center;}
.plx-sheet{fill:rgba(255,255,255,.9);opacity:0;transform-box:fill-box;transform-origin:center;}
.plx-s1{animation:plxPaper 1s ease .3s forwards;--x:-260px;--y:-40px;}
.plx-s2{animation:plxPaper 1s ease .5s forwards;--x:260px;--y:30px;}
.plx-s3{animation:plxPaper 1s ease .7s forwards;--x:-200px;--y:90px;}
@keyframes plxPaper{0%{opacity:0;transform:translate(var(--x),var(--y)) rotate(-25deg) scale(1)}
25%{opacity:1}80%{opacity:1}100%{opacity:0;transform:translate(0,0) rotate(0) scale(.1)}}
.plx-title{font-family:'IBM Plex Sans','Segoe UI',Arial,sans-serif;font-weight:800;font-size:68px;
letter-spacing:7px;text-anchor:middle;fill:url(#plxGrad);fill-opacity:0;stroke:#fff;stroke-width:1.6;
stroke-dasharray:320;stroke-dashoffset:320;
animation:plxDraw 1.3s ease 1s forwards,plxFill .7s ease 2s forwards;}
@keyframes plxFill{to{fill-opacity:1;stroke-width:0}}
.plx-shine{fill:url(#plxSheen);transform:translateX(-380px);animation:plxShine .9s ease 2.7s forwards;}
@keyframes plxShine{to{transform:translateX(380px)}}
.plx-tag{font-family:'IBM Plex Sans','Segoe UI',Arial,sans-serif;font-size:17px;letter-spacing:5px;
text-anchor:middle;fill:#fff;opacity:0;animation:plxTag .8s ease 2.4s forwards;}
@keyframes plxTag{from{opacity:0;transform:translateY(10px)}to{opacity:.85;transform:translateY(0)}}
.plx-barbg{fill:rgba(255,255,255,.18)}
.plx-bar{fill:url(#plxBarGrad);transform-box:fill-box;transform-origin:left center;transform:scaleX(0);
animation:plxBar 3.3s ease .2s forwards;}
@keyframes plxBar{to{transform:scaleX(1)}}
</style>
<div id="plx-splash">
<div class="plx-orb plx-o1"></div><div class="plx-orb plx-o2"></div><div class="plx-orb plx-o3"></div>
%%DUST%%
<svg class="plx-art" viewBox="0 0 720 420" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="plxGrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".5" stop-color="#C7D2FE"/><stop offset="1" stop-color="#67E8F9"/></linearGradient>
<linearGradient id="plxSheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="plxBarGrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#06B6D4"/><stop offset=".5" stop-color="#8B5CF6"/><stop offset="1" stop-color="#EC4899"/></linearGradient>
<clipPath id="plxClip"><text class="plx-clipt" x="360" y="268" style="font-family:'IBM Plex Sans','Segoe UI',Arial,sans-serif;font-weight:800;font-size:68px;letter-spacing:7px;text-anchor:middle">PaperLens</text></clipPath>
</defs>
<circle class="plx-orbit" cx="360" cy="115" r="78"/>
<rect class="plx-sheet plx-s1" x="352" y="107" width="22" height="28" rx="3"/>
<rect class="plx-sheet plx-s2" x="352" y="107" width="22" height="28" rx="3"/>
<rect class="plx-sheet plx-s3" x="352" y="107" width="22" height="28" rx="3"/>
<circle class="plx-ring" cx="352" cy="108" r="40"/>
<line class="plx-handle" x1="381" y1="137" x2="408" y2="164"/>
<circle class="plx-dot" cx="352" cy="108" r="8"/>
<text class="plx-title" x="360" y="268">PaperLens</text>
<g clip-path="url(#plxClip)"><rect class="plx-shine" x="300" y="205" width="120" height="80" transform="skewX(-20)"/></g>
<text class="plx-tag" x="360" y="314">ASK YOUR PAPERS ANYTHING</text>
<rect class="plx-barbg" x="250" y="350" width="220" height="4" rx="2"/>
<rect class="plx-bar" x="250" y="350" width="220" height="4" rx="2"/>
</svg>
</div>
"""

_KEYFRAMES = ["plxOut", "plxFloat", "plxRise", "plxSpin", "plxFadeIn", "plxDraw",
              "plxPulse", "plxPaper", "plxFill", "plxShine", "plxTag", "plxBar"]


def _dust():
    rnd = random.Random(7)
    out = ""
    for _ in range(16):
        s = rnd.randint(3, 7)
        out += (f'<i class="plx-dust" style="left:{rnd.randint(3, 97)}%;width:{s}px;height:{s}px;'
                f'animation-delay:{rnd.random() * 3:.2f}s"></i>')
    return out


def _fresh_html():
    """Unique animation names per play, so the animation always starts fresh."""
    n = st.session_state.get("splash_n", 0) + 1
    st.session_state.splash_n = n
    html = SPLASH_HTML.replace("%%DUST%%", _dust())
    for k in _KEYFRAMES:
        html = html.replace(k, f"{k}{n}")
    return html.replace('id="plx-splash"', f'id="plx-splash" data-run="{n}"')


def show_splash(force=False):
    """Intro (4.5s), once per session."""
    slot = st.empty()
    if force:
        st.session_state.splash_done = False
    if not st.session_state.get("splash_done", False):
        slot.markdown(_fresh_html(), unsafe_allow_html=True)
        st.session_state.splash_done = True
