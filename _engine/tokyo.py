#!/usr/bin/env python3
"""Story Ferrari California 2009 (anuncio 4178, stand365.pt/anuncio/ferrari-california-2009).
Uso: tokyo.py  -> escreve tokyo-drift/index.html, timeline.json, audio/events.json, audio/script.json"""
import json
from pathlib import Path
from engine import ROOT, box, build, capline, logo

F = ROOT / "tokyo-drift/fotos"
D = ROOT / "tokyo-drift"

VOZ = {"voice": "WG4z7mVwYbBsuZ4tvxzm", "model": "fal-ai/elevenlabs/tts/eleven-v3", "language_code": "pt", "stability": 0.5, "atempo": 1.0}
# (id, legenda no ecra, palavras destacadas, texto falado). So dados que estao no anuncio.
FALAS = [
    ("ta", "Ferrari California. Dois mil e nove.", {"Ferrari", "California."}, "Ferrari California. Dois mil e nove."),
    ("tb", "V8 de 4,3 litros. 460 cavalos.", {"V8", "460"}, "V8 de quatro vírgula três litros. Quatrocentos e sessenta cavalos."),
    ("tc", "Dos 0 aos 100 em 4 segundos. Interior em pele vermelha.", {"0", "100", "4", "vermelha."}, "Zero aos cem em quatro segundos. Interior em pele vermelha."),
    ("td", "127 000 €. Vê em stand365.pt", {"127", "000"}, "Cento e vinte e sete mil euros. Vê em stand três seis cinco ponto pê tê."),
]

CSS = r"""
.blob{position:absolute;border-radius:50%;filter:blur(110px);opacity:.6}
.stripes{position:absolute;inset:-200px;background:repeating-linear-gradient(-24deg,rgba(139,92,246,.10) 0 38px,transparent 38px 120px)}
.frame{position:absolute;overflow:hidden;border-radius:40px;background:#18181B;border:3px solid rgba(167,139,250,.6);box-shadow:0 0 0 10px rgba(124,58,237,.18),0 50px 90px -30px rgba(124,58,237,.8)}
.frame img{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover}
.fullimg{position:absolute;left:0;top:0;width:1080px;height:1500px;overflow:hidden}
.fullimg img{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover}
.fade-b{position:absolute;left:0;top:0;width:1080px;height:1920px;background:linear-gradient(180deg,rgba(9,9,11,.55) 0%,rgba(9,9,11,0) 22%,rgba(9,9,11,0) 50%,rgba(9,9,11,.85) 70%,#09090B 78%)}
.badge{display:inline-block;font:800 34px/1 Manrope;letter-spacing:.01em;padding:20px 30px;border-radius:18px;color:#fff}
.badge.prem{background:linear-gradient(90deg,#f59e0b,#f97316);box-shadow:0 14px 34px -10px rgba(245,158,11,.7)}
.badge.vio{background:linear-gradient(90deg,#8b5cf6,#6d28d9);box-shadow:0 14px 34px -10px rgba(139,92,246,.8)}
.badge.dk{background:rgba(9,9,11,.72);border:2px solid rgba(196,181,253,.5)}
.gl{background:rgba(9,9,11,.74);border:2px solid rgba(167,139,250,.55);border-radius:34px;padding:30px 40px;backdrop-filter:blur(14px);box-shadow:0 30px 70px -30px rgba(124,58,237,.8)}
.lab{font:800 30px/1 Manrope;letter-spacing:.18em;color:#c4b5fd}
.big{font:800 168px/.95 Manrope;letter-spacing:-.05em;color:#fff}
.big small{font:800 64px/1 Manrope;letter-spacing:-.02em;color:#c4b5fd;margin-left:14px}
.track{height:22px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden;margin-top:26px}
.fill{height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#8b5cf6,#f59e0b,#ef4444)}
.chip{display:inline-block;font:800 36px/1 Manrope;padding:22px 30px;border-radius:999px;background:#6d28d9;color:#fff;margin:0 12px 14px 0;border:2px solid #a78bfa}
.chip.red{background:#b91c1c;border-color:#fca5a5}
.price{font:800 200px/.92 Manrope;letter-spacing:-.06em;background:linear-gradient(180deg,#fff 20%,#fcd34d 70%,#f59e0b 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 18px 40px rgba(245,158,11,.45))}
.cta{display:inline-block;font:800 52px/1 Manrope;padding:30px 48px;border-radius:999px;background:linear-gradient(90deg,#8b5cf6,#6d28d9);color:#fff;box-shadow:0 26px 60px -18px rgba(139,92,246,.95);border:3px solid #ddd6fe}
.sub{font:600 38px/1.25 Inter;color:#d4d4d8}
.credchip{display:inline-block;font:600 26px/1 Inter;padding:12px 18px;border-radius:999px;background:rgba(0,0,0,.55);color:#e4e4e7}
.slash{position:absolute;top:-200px;left:-700px;width:520px;height:2400px;background:linear-gradient(90deg,#6d28d9,#a78bfa);transform:skewX(-18deg);opacity:0;z-index:40}
.flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:41;pointer-events:none}
.streak{position:absolute;height:5px;border-radius:5px;background:linear-gradient(90deg,transparent,rgba(196,181,253,.9),#fff);opacity:0;z-index:30;left:0}
.vig{position:absolute;inset:0;z-index:29;pointer-events:none;background:radial-gradient(ellipse at 50% 45%,transparent 55%,rgba(0,0,0,.55) 100%)}
.ttl{position:absolute;left:72px;opacity:0;font-family:Manrope;font-weight:800;color:#fff;letter-spacing:-.05em;white-space:nowrap;text-shadow:0 10px 40px rgba(0,0,0,.6)}
"""


def img(name, cls="", style="", i=None):
    return f'<img src="assets/{name}" {"id=%s" % chr(34) + i + chr(34) if i else ""} style="{style}" data-layout-allow-overflow alt="">'


def glow_bg(blur_img=None):
    h = ""
    if blur_img:
        h += (f'<div class="a" style="left:-120px;top:-120px;width:1320px;height:2160px;overflow:hidden" data-layout-allow-overflow>'
              f'<img src="assets/{blur_img}" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;filter:blur(46px) brightness(.45) saturate(1.3)" data-layout-allow-overflow alt=""></div>')
    h += '<div class="stripes" data-layout-allow-overflow></div>'
    h += '<div class="blob" data-kb="1,1.3,0,0,-90,60" data-layout-allow-overflow style="left:560px;top:-200px;width:700px;height:700px;background:#7c3aed"></div>'
    h += '<div class="blob" data-kb="1,1.25,0,0,70,-60" data-layout-allow-overflow style="left:-300px;top:1250px;width:760px;height:760px;background:#f59e0b;opacity:.35"></div>'
    return h


def counter(span_id, frm, to, t, dur, fmt="int"):
    """Contador animado em GSAP (t = segundos absolutos)."""
    f = "Math.round(o.v)" if fmt == "int" else "o.v.toFixed(1)"
    return (f'(function(){{var o={{v:{frm}}},el=document.getElementById("{span_id}");'
            f'tl.to(o,{{v:{to},duration:{dur},ease:"power2.inOut",onUpdate:function(){{el.textContent={f}}}}},{t});}})();')


def transition(t, kind="slash"):
    """Corte com risco violeta + flash branco (t = segundos absolutos do corte)."""
    return (f'tl.fromTo("#slash",{{x:0,opacity:.95}},{{x:2300,opacity:.95,duration:.42,ease:"power3.in"}},{t}-0.30);'
            f'tl.set("#slash",{{opacity:0}},{t}+0.13);'
            f'tl.fromTo("#flash",{{opacity:0}},{{opacity:.5,duration:.05,ease:"none"}},{t}-0.04);tl.to("#flash",{{opacity:0,duration:.22,ease:"power2.out"}},{t}+0.01);')


def shake(sid, t, amp=16):
    return (f'tl.fromTo("#{sid}",{{x:{-amp},y:{-amp//2}}},{{x:0,y:0,duration:.5,ease:"elastic.out(1,0.25)"}},{t});')


def slam(el, t, side, dur=.5):
    x = -1100 if side == "l" else 1100
    return (f'tl.fromTo("{el}",{{x:{x},skewX:{-22 if side == "l" else 22},opacity:1}},{{x:0,skewX:-8,opacity:1,duration:{dur},ease:"expo.out"}},{t});')


# ------------------------------------------------------------------ cenas
# Cena 1: gancho
s1 = (glow_bg("p1.jpg") +
      '<div class="ttl" id="t-fer" style="top:470px;font-size:176px">FERRARI</div>'
      '<div class="ttl" id="t-cal" style="top:652px;font-size:122px;background:linear-gradient(90deg,#c4b5fd,#8b5cf6);-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none;filter:drop-shadow(0 10px 30px rgba(124,58,237,.7))">CALIFORNIA</div>' +
      box(72, 376, 936, '<span class="badge prem">⭐ Premium</span> <span class="badge vio">2009</span> <span class="badge dk">📍 Alcochete</span>', a="pop", d=.1) +
      '<div class="frame" id="card1" style="left:72px;top:830px;width:936px;height:570px" data-a="rise" data-d=".5">'
      '<img id="p1c" src="assets/p1.jpg" data-kb="1.0,1.18,0,0,-30,-10" data-layout-allow-overflow style="object-position:50% 60%" alt=""></div>' +
      capline("ta", 1424, FALAS[0][1], FALAS[0][2]))
js1 = (slam("#t-fer", "@T0+0.12", "l") + slam("#t-cal", "@T0+0.28", "r") +
       'tl.fromTo("#t-fer",{scale:1},{scale:1.0,duration:.01},@T0);' + shake("s1", "@T0+0.4", 14))

# Cena 2: potencia (retrato full-bleed + potenciometro)
s2 = ('<div class="bgd" style="position:absolute;inset:0"></div>'
      '<div class="fullimg" data-layout-allow-overflow><img src="assets/p2.jpg" data-kb="1.0,1.12,0,0,0,-30" data-layout-allow-overflow alt="" style="object-position:50% 62%"></div>'
      '<div class="fade-b" data-layout-allow-overflow></div>' +
      box(72, 376, 936,
          '<div class="gl"><div class="lab">POTÊNCIA</div>'
          '<div class="big"><span id="hp">0</span><small>cv</small></div>'
          '<div class="track"><div class="fill" id="hpbar"></div></div></div>', a="left", d=.15) +
      box(72, 780, 936, '<span class="chip">V8 · 4,3 L</span><span class="chip">Gasolina</span><span class="chip">Automático</span>', a="up", d=.9) +
      capline("tb", 1424, FALAS[1][1], FALAS[1][2]))
js2 = (counter("hp", 0, 460, "@T0+0.45", 2.4) +
       'tl.fromTo("#hpbar",{width:"0%"},{width:"100%",duration:2.4,ease:"power2.inOut"},@T0+0.45);' +
       'tl.fromTo("#hpbar",{filter:"brightness(1)"},{filter:"brightness(1.6)",duration:.18,yoyo:true,repeat:3,ease:"none"},@T0+2.0);' +
       transition("@T0") + shake("s2", "@T0+2.9", 12))

# Cena 3: interior + 0-100
s3 = (glow_bg("p5.jpg") +
      '<div class="frame" style="left:0;top:300px;width:1080px;height:900px;border-radius:0;border-left:0;border-right:0">'
      '<img id="i5" src="assets/p5.jpg" data-kb="1.0,1.16,0,0,-20,0" data-layout-allow-overflow alt="">'
      '<img id="i7" src="assets/p7.jpg" data-kb="1.0,1.12,0,0,0,0" data-layout-allow-overflow style="opacity:0" alt=""></div>' +
      box(72, 376, 936,
          '<div class="gl" style="display:inline-block"><div class="lab">0–100 KM/H</div>'
          '<div class="big" style="font-size:150px"><span id="sec">0.0</span><small>s</small></div></div>', a="right", d=.2) +
      box(72, 1236, 936, '<span class="chip red">Interior em pele vermelha</span><span class="chip">85 000 km</span>', a="up", d=.8) +
      box(72, 1340, 700, '<span class="credchip">Dados do anúncio</span>', a="fade", d=1.1) +
      capline("tc", 1424, FALAS[2][1], FALAS[2][2]))
js3 = (counter("sec", 0, 4, "@s:tc+0.0", 1.5, "dec") +
       'tl.to("#i5",{opacity:0,duration:.25,ease:"none"},@s:tc+1.55);tl.to("#i7",{opacity:1,duration:.25,ease:"none"},@s:tc+1.55);' +
       transition("@T0") + shake("s3", "@T0+0.05", 14) + shake("s3", "@s:tc+1.55", 10))

# Cena 4: preco + CTA
s4 = (glow_bg("p10.jpg") +
      box(72, 374, 936, '<span class="badge prem">⭐ Premium</span> <span class="badge dk">Ferrari California · 2009</span>', a="pop", d=.1) +
      '<div class="frame" style="left:72px;top:470px;width:936px;height:520px" data-a="rise" data-d=".25">'
      '<img src="assets/p4.jpg" data-kb="1.0,1.15,0,0,-26,0" data-layout-allow-overflow alt=""></div>' +
      '<div class="a" id="price" style="left:60px;top:1000px;width:960px;opacity:0"><div class="price">127 000 €</div></div>' +
      box(72, 1230, 936, '<div class="sub">460 cv · 85 000 km · Gasolina · Automático</div>', a="up", d=.8) +
      '<div class="a" id="cta" style="left:72px;top:1318px;opacity:0"><span class="cta">stand365.pt</span></div>' +
      capline("td", 1448, FALAS[3][1], FALAS[3][2]))
js4 = (transition("@T0") +
       'tl.fromTo("#price",{scale:2.4,opacity:0,y:-30},{scale:1,opacity:1,y:0,duration:.42,ease:"expo.out"},@s:td);'
       'tl.fromTo("#price",{x:0},{x:0},@s:td);' + shake("s4", "@s:td+0.14", 20) +
       'tl.fromTo("#cta",{y:60,opacity:0,scale:.85},{y:0,opacity:1,scale:1,duration:.5,ease:"back.out(2)"},@s:td+1.1);'
       'tl.fromTo("#cta",{rotation:-2},{rotation:0,duration:.6,ease:"elastic.out(1,.3)"},@s:td+1.1);'
       'tl.fromTo("#cta span",{boxShadow:"0 0 0 0 rgba(167,139,250,.9)"},{boxShadow:"0 0 0 36px rgba(167,139,250,0)",duration:.8,repeat:2,ease:"power2.out"},@s:td+1.6);')

# ------------------------------------------------------------------ sobreposicao (persistente, por cima das cenas)
import random
R = random.Random(365)
streaks = []
for k in range(26):
    y = R.randint(200, 1750); w = R.randint(240, 760); t = round(R.uniform(0, 19), 2); dur = round(R.uniform(.35, .7), 2)
    streaks.append(f'<div class="streak" id="st{k}" style="top:{y}px;width:{w}px"></div>')
gjs = "".join(f'tl.fromTo("#st{k}",{{x:1250,opacity:.9}},{{x:-1300,opacity:.9,duration:{round(R.uniform(.35, .7), 2)},ease:"none"}},{round(R.uniform(0, 19), 2)});'
              f'tl.set("#st{k}",{{opacity:0}},{round(R.uniform(19.1, 19.4), 2)});' for k in range(26))
# todas as riscas comecam invisiveis; cada uma so aparece durante o seu movimento
gjs = "".join(f'tl.set("#st{k}",{{opacity:0}},0);' for k in range(26)) + ""
R = random.Random(365)
for k in range(26):
    t = round(R.uniform(0.2, 18.5), 2); dur = round(R.uniform(.3, .6), 2)
    gjs += f'tl.fromTo("#st{k}",{{x:1250,opacity:.85}},{{x:-1300,opacity:.85,duration:{dur},ease:"none"}},{t});tl.set("#st{k}",{{opacity:0}},{round(t + dur + .02, 2)});'
overlay = ('<div class="vig" data-layout-allow-overflow></div>' + "".join(streaks) +
           '<div class="slash" id="slash" data-layout-allow-overflow></div><div class="flash" id="flash"></div>'
           f'<div class="a" style="left:72px;top:252px;z-index:35">{logo(54)}</div>')

def _ir(js):
    return js.replace("duration:", "immediateRender:false,duration:")


spec = dict(
    id="stand365-tokyo-drift", dir="tokyo-drift", title="Story Ferrari California 2009", css=CSS,
    assets={"p1.jpg": F / "f01.jpg", "p2.jpg": F / "f02.jpg", "p4.jpg": F / "f05.jpg", "p5.jpg": F / "f06.jpg", "p7.jpg": F / "f08.jpg", "p10.jpg": F / "f10.jpg"},
    overlay=overlay, globaljs=_ir(gjs),
    scenes=[
        dict(id="s1", min=3.0, bg="bgd", html=s1, js=_ir(js1), lines=["ta"], lead=.5, gap=.25, tail=.3,
             sfx=[(0.0, "screech", .55), (0.12, "hit", .55), (0.28, "whoosh", .3)]),
        dict(id="s2", min=3.2, bg="bgd", html=s2, js=_ir(js2), lines=["tb"], lead=.3, gap=.25, tail=.35,
             sfx=[(-0.25, "whoosh", .4), (0.0, "gear", .5), (0.45, "rev", .6), (2.95, "bov", .5)]),
        dict(id="s3", min=3.4, bg="bgd", html=s3, js=_ir(js3), lines=["tc"], lead=.3, gap=.25, tail=.35,
             sfx=[(-0.25, "whoosh", .4), (0.0, "screech", .55), ("s:tc", "tick", .5), ("s:tc+0.3", "tick", .5), ("s:tc+0.6", "tick", .5), ("s:tc+0.9", "tick", .5), ("s:tc+1.2", "tick", .5), ("s:tc+1.55", "hit", .55)]),
        dict(id="s4", min=4.2, bg="bgd", html=s4, js=_ir(js4), lines=["td"], lead=.4, gap=.25, tail=.9,
             sfx=[(-0.25, "whoosh", .4), ("s:td", "hit", .75), ("s:td+0.2", "ding", .4), ("s:td+1.1", "whoosh", .35)]),
    ])

if __name__ == "__main__":
    (D / "audio").mkdir(parents=True, exist_ok=True)
    (D / "audio/script.json").write_text(json.dumps(dict(VOZ, scenes=[dict(id="tokyo", lines=[dict(out=f[0], text=f[3]) for f in FALAS])]), ensure_ascii=False, indent=1))
    tot, real = build(spec)
    print("total", tot, "voz real" if real else "duracoes estimadas")
