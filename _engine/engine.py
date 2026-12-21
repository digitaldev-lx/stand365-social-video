#!/usr/bin/env python3
"""Motor dos videos de teste: spec -> index.html (HyperFrames/GSAP) + timeline.json + audio/events.json.

Duracoes: se existir audio/vo/<id>.wav usa-se a duracao real; senao estima-se (15 caracteres/s).
Marcadores no JS de cada cena: @T0 inicio da cena, @D duracao, @s:ID e @e:ID inicio/fim da linha de voz."""
import json, re, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
_UID = iter(range(9999))


def wav_dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


def src_css():
    return BASE_CSS


BASE_CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,sans-serif;color:#fff;background:#09090B}
.bgd{background:#09090B}
.pill{display:inline-block;font:800 34px/1 Manrope;padding:20px 30px;border-radius:999px;background:rgba(9,9,11,.6);border:2px solid rgba(255,255,255,.3);letter-spacing:.02em}
.caption{font:800 54px/1.18 Manrope;letter-spacing:-.02em;background:rgba(9,9,11,.78);border:2px solid rgba(139,92,246,.45);padding:22px 30px;border-radius:30px;width:936px;backdrop-filter:blur(8px)}
.caption b{font-weight:800;color:#fff}.caption b.hot{color:#2e1065;background:#c4b5fd;padding:0 12px;border-radius:12px}
"""


EXTRA_CSS = r"""
html,body{width:1080px;height:1920px;overflow:hidden}
#root{position:relative;width:100%;height:100%;overflow:hidden}
.sc{position:absolute;inset:0;opacity:0}
.a{position:absolute}
.l{display:block;width:max-content;max-width:100%}
.cap-in{display:block}
.caption b{display:inline-block}
.phone{box-sizing:content-box}
.ph{position:absolute;overflow:hidden}.ph img{display:block;width:100%;height:100%;object-fit:cover}
.hide{opacity:0}
.cardx{position:absolute;overflow:hidden;border-radius:32px;border:3px solid rgba(148,183,255,.45);box-shadow:0 40px 80px -24px rgba(10,102,255,.65);background:#0B1220}
.cardx.pro{border-color:rgba(196,181,253,.45);box-shadow:0 40px 80px -24px rgba(124,58,237,.65)}
.cardx img{position:absolute;display:block;max-width:none}
.glowring{position:absolute;border:6px solid #fff;border-radius:999px;box-shadow:0 0 44px 10px rgba(255,61,110,.65);opacity:0;z-index:7}
.chipx{display:inline-block;font:800 40px/1 Manrope;letter-spacing:-.02em;padding:24px 34px;border-radius:999px;background:#fff;color:#0642A7}
"""


def logo(size=46):
    h = round(size * 1.15)
    return (f'<div class="logo" style="background:rgba(9,9,11,.62);padding:.3em .6em;border-radius:999px;border:2px solid rgba(167,139,250,.35);display:inline-flex;align-items:center;font-size:{size}px">'
            f'<img src="assets/stand365-logo.png" style="height:{h}px;width:auto;display:block" alt="Stand365.pt"></div>')


ICON = {
    "pin": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12Z"/><circle cx="12" cy="9" r="2.5"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "star": '<path d="m12 3 2.7 5.8 6.3.7-4.7 4.3 1.3 6.2L12 16.8 6.4 20l1.3-6.2L3 9.5l6.3-.7Z"/>',
    "bookmark": '<path d="M6 3.5h12V21l-6-4-6 4Z"/>',
}


def icon(n, s=40):
    return f'<svg class="ic" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">{ICON[n]}</svg>'


def box(x, y, w, inner, cls="", style="", h=None, a=None, d=0, i=None):
    hh = f"height:{h}px;" if h else ""
    at = (f' data-a="{a}" data-d="{d}"' if a else "") + (f' id="{i}"' if i else "")
    return f'<div class="a {cls}" style="left:{x}px;top:{y}px;width:{w}px;{hh}{style}"{at}>{inner}</div>'


def lines(*ls, cls=""):
    return "".join(f'<span class="l {cls}">{l}</span>' for l in ls)


def capline(lid, y, text, hot, tone="blue"):
    norm = lambda w: re.sub(r"[^\wáàâãéêíóôõúç²-]", "", w.lower())
    hw = {norm(h) for h in hot if isinstance(h, str)}
    spans = " ".join(f'<b class="hot">{w}</b>' if (k in hot or norm(w) in hw) else f"<b>{w}</b>" for k, w in enumerate(text.split()))
    return f'<div class="a caption {tone}" data-line="{lid}" style="left:72px;top:{y}px;width:936px;opacity:0"><div class="cap-in">{spans}</div></div>'


def credit(t, y=1494):
    return box(72, y, 828, f'<span class="credchip">{t}</span>', a="fade", d=.2)


def cardx(img, x, y, w, cx, cy, cw, ch, cls="", i=None, op=1):
    """Recorte de captura real (coordenadas CSS 390x844)."""
    s = w / cw
    h = round(ch * s)
    im = f'<img src="assets/{img}" style="width:{390*s:.1f}px;left:{-cx*s:.1f}px;top:{-cy*s:.1f}px;opacity:{op}" alt="" data-layout-allow-overflow>'
    return f'<div class="cardx {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"{(" id=%s" % chr(34) + i + chr(34)) if i else ""}>{im}</div>', s, h


def stack(prefix, names, cx, cy, s):
    st = f"width:{390*s:.1f}px;left:{-cx*s:.1f}px;top:{-cy*s:.1f}px"
    return "".join(f'<img id="{prefix}-{k}" src="assets/{n}" style="{st};opacity:{1 if k == 0 else 0}" alt="" data-layout-allow-overflow>' for k, n in enumerate(names))


def dot(i):
    return f'<div class="dot" id="{i}" style="position:absolute;left:0;top:0;width:0;height:0;opacity:0;z-index:9"><i class="rp"></i><i class="core"></i></div>'


DOTCSS = """.dot i{position:absolute;display:block;border-radius:50%}.core{left:-55px;top:-55px;width:110px;height:110px;border:6px solid #fff;background:rgba(255,61,110,.38);box-shadow:0 0 0 5px rgba(0,18,63,.55),0 0 44px 12px rgba(255,61,110,.5)}.rp{left:-55px;top:-55px;width:110px;height:110px;border:7px solid #FF3D6E;opacity:0}"""


def build(V, final=False):
    D = ROOT / V["dir"]
    A = D / "assets"
    A.mkdir(parents=True, exist_ok=True)
    for name, src in V["assets"].items():
        out = A / name
        s = Path(src)
        if s.suffix == ".webp":
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(s), "-q:v", "2", str(out)], check=True)
        else:
            shutil.copy(s, out)
    for f in ["Manrope.ttf", "Inter.ttf"]:
        shutil.copy(HERE / "assets" / f, A / f)
    shutil.copy(HERE / "assets/gsap.min.js", A / "gsap.min.js")
    shutil.copy(HERE / "assets/stand365-logo.png", A / "stand365-logo.png")

    # ---- tempos
    script = json.loads((D / "audio/script.json").read_text()) if (D / "audio/script.json").exists() else {"scenes": []}
    texts = {ln["out"]: ln["text"] for sc in script["scenes"] for ln in sc["lines"]}
    t = 0.0
    scenes, events, plan = [], [], []
    real = True
    for sc in V["scenes"]:
        t0 = t
        cur = sc.get("lead", 0.35)
        lt = {}
        for lid in sc.get("lines", []):
            w = D / "audio/vo" / f"{lid}.wav"
            if w.exists():
                dur = wav_dur(w)
            else:
                real = False
                dur = len(texts.get(lid, "x" * 40)) / V.get("cps", 15.0) + 0.25
            lt[lid] = (cur, dur)
            cur += dur + sc.get("gap", 0.3)
        dur = max(sc["min"], cur + sc.get("tail", 0.4)) if sc.get("lines") else sc["min"]
        scenes.append((sc, t0, dur, lt))
        plan.append({"plano": sc["id"], "start": round(t0, 3), "dur": round(dur, 3), "lines": [{"id": k, "start": round(v[0], 3), "dur": round(v[1], 3), "abs": round(t0 + v[0], 3)} for k, v in lt.items()]})
        for e in sc.get("sfx", []):
            rel, kind, g = e[0], e[1], e[2]
            if isinstance(rel, str):  # "s:ID+0.1" ou "e:ID"
                m = re.match(r"([se]):(\w+)([+-][\d.]+)?", rel)
                base = lt[m.group(2)][0] + (lt[m.group(2)][1] if m.group(1) == "e" else 0)
                rel = base + float(m.group(3) or 0)
            events.append({"t": round(t0 + rel, 3), "kind": kind, "g": g})
        t += dur
    total = round(t, 3)

    def sub(js, t0, dur, lt):
        def rep(m):
            k, lid = m.group(1), m.group(2)
            return f"{t0 + lt[lid][0] + (lt[lid][1] if k == 'e' else 0):.3f}"
        js = re.sub(r"@([se]):(\w+)", rep, js)
        return js.replace("@T0", f"{t0:.3f}").replace("@D", f"{dur:.3f}")

    html, js = [], []
    for k, (sc, t0, dur, lt) in enumerate(scenes):
        sid = f"s{k+1}"
        html.append(f'<div class="sc {sc.get("bg", "")}" id="{sid}">{sc["html"]}</div>')
        fin = 0.0 if k == 0 else 0.3
        js.append(f'tl.set("#{sid}",{{opacity:1}},{max(0, t0 - 0.0):.3f});' if k == 0 else f'tl.fromTo("#{sid}",{{opacity:0}},{{opacity:1,duration:.3,ease:"none"}},{t0-0.3:.3f});')
        if k < len(scenes) - 1:
            js.append(f'tl.to("#{sid}",{{opacity:0,duration:.3,ease:"none"}},{t0+dur-0.3:.3f});')
        # entradas por data-a
        js.append(f'''(function(){{document.querySelectorAll("#{sid} [data-a]").forEach(function(el){{var a=el.dataset.a,d=parseFloat(el.dataset.d||0),f={{opacity:0}},tt={{opacity:1,duration:.5,ease:"power3.out"}};
if(a==="up"){{f.y=44;tt.y=0}}else if(a==="pop"){{f.scale=.86;tt.scale=1;tt.ease="back.out(1.8)"}}else if(a==="left"){{f.x=-70;tt.x=0}}else if(a==="right"){{f.x=70;tt.x=0}}else if(a==="rise"){{f.y=120;tt.y=0;tt.duration=.7;tt.ease="expo.out"}}
tl.fromTo(el,f,tt,{t0:.3f}+d)}})}})();''')
        for lid, (s0, d0) in lt.items():
            js.append(f'(function(){{var e=document.querySelector("#{sid} [data-line={lid}]");if(e){{tl.fromTo(e,{{opacity:0,y:20}},{{opacity:1,y:0,duration:.25,ease:"power2.out"}},{t0+s0:.3f});tl.to(e,{{opacity:0,duration:.2}},{t0+s0+d0+.12:.3f});}}}})();')
        # Ken Burns
        js.append(f'''document.querySelectorAll("#{sid} [data-kb]").forEach(function(el){{var p=el.dataset.kb.split(",").map(Number);tl.fromTo(el,{{scale:p[0],x:p[2],y:p[3]||0}},{{scale:p[1],x:p[4],y:p[5]||0,duration:{dur+0.6:.3f},ease:"none"}},{t0:.3f});}});''')
        if sc.get("js"):
            js.append(sub(sc["js"], t0, dur, lt))

    (D / "timeline.json").write_text(json.dumps({"total": total, "estimated": not real, "planos": plan}, indent=1))
    (D / "audio").mkdir(exist_ok=True)
    (D / "audio/events.json").write_text(json.dumps(events, indent=1))
    page = f'''<!DOCTYPE html><html lang="pt-PT"><head><meta charset="utf-8"><title>{V["title"]}</title><style>{src_css()}{EXTRA_CSS}{DOTCSS}
@font-face{{font-family:Manrope;src:url("assets/Manrope.ttf") format("truetype");font-weight:200 800}}
@font-face{{font-family:Inter;src:url("assets/Inter.ttf") format("truetype");font-weight:100 900}}
html,body,#root{{height:{V.get("h", 1920)}px}}
{V.get("css", "")}</style></head><body>
<div id="root" data-composition-id="{V["id"]}" data-start="0" data-duration="{total}" data-width="1080" data-height="{V.get("h", 1920)}">
{V.get("persist", "")}
{"".join(html)}
{V.get("overlay", "")}
</div>
<script src="assets/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
{V.get("globaljs", "")}
window.__timelines["{V["id"]}"] = tl;
</script></body></html>'''
    (D / "index.html").write_text(page)
    return total, real
