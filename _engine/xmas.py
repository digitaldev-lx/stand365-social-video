#!/usr/bin/env python3
"""22 stories Natal/Ano Novo (21-31/12/2026, 2 por dia). Uso: xmas.py [id ...]  (sem args = todos)
Escreve natal-2026/<id>/{index.html,timeline.json,audio/script.json,audio/events.json,style.txt}"""
import json, random, sys
from pathlib import Path
from engine import ROOT, box, build, capline, logo
from tokyo import CSS as TCSS, transition, shake, slam, _ir

OUT = ROOT / "natal-2026"
DAD = OUT / "_dados"
CARROS = {c["id"]: c for c in json.load(open(DAD / "carros.json"))}
VOZ = {"voice": "WG4z7mVwYbBsuZ4tvxzm", "model": "fal-ai/elevenlabs/tts/eleven-v3", "language_code": "pt", "stability": 0.5, "atempo": 1.0}


# ------------------------------------------------------------ numeros por extenso (PT-PT)
U = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezasseis dezassete dezoito dezanove".split()
Td = "x x vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
Hd = "x cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()


def n99(n): return U[n] if n < 20 else Td[n // 10] + (f" e {U[n % 10]}" if n % 10 else "")


def n999(n):
    if n == 100: return "cem"
    h, r = divmod(n, 100)
    if h == 0: return n99(r)
    return Hd[h] + (f" e {n99(r)}" if r else "")


def num(n):
    if n < 1000: return n999(n)
    th, r = divmod(n, 1000)
    a = "mil" if th == 1 else n999(th) + " mil"
    if not r: return a
    return a + (" e " if (r < 100 or r % 100 == 0) else " ") + n999(r)


def fmt(n): return f"{n:,}".replace(",", " ")


# ------------------------------------------------------------ CSS festivo
CSS = TCSS + r"""
.fest{font:800 150px/.98 Manrope;letter-spacing:-.045em;color:#fff;text-shadow:0 12px 44px rgba(0,0,0,.55)}
.fest.gold,.gold{text-shadow:none;background:linear-gradient(180deg,#fff 10%,#fde68a 55%,#f59e0b 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 14px 34px rgba(245,158,11,.4))}
.orb{position:absolute;left:390px;width:300px;height:300px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:170px;line-height:1;background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.28),rgba(124,58,237,.55) 60%,rgba(46,16,101,.85));border:4px solid rgba(253,230,138,.7);box-shadow:0 0 0 14px rgba(245,158,11,.14),0 0 90px 14px rgba(245,158,11,.4),0 40px 80px -20px rgba(124,58,237,.9)}
.ring{position:absolute;left:340px;width:400px;height:400px;border-radius:50%;border:5px solid rgba(253,230,138,.6);opacity:0}
.snow{position:absolute;border-radius:50%;background:#fff;z-index:31;opacity:.85}
.fwp{position:absolute;width:12px;height:12px;border-radius:50%;opacity:0;z-index:33;box-shadow:0 0 18px 4px currentColor}
.msgt{font:800 84px/1.04 Manrope;letter-spacing:-.035em;color:#fff}
.msgs{font:500 42px/1.32 Inter;color:#e4e4e7;margin-top:22px}
.cta2{display:inline-block;font:800 54px/1 Manrope;padding:30px 50px;border-radius:999px;background:linear-gradient(90deg,#f59e0b,#f97316);color:#1c1003;box-shadow:0 26px 60px -18px rgba(245,158,11,.9);border:3px solid #fde68a}
.pricex{font:800 190px/.92 Manrope;letter-spacing:-.06em;background:linear-gradient(180deg,#fff 20%,#fcd34d 70%,#f59e0b 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 18px 40px rgba(245,158,11,.45))}
"""


def glow(theme, photo=None):
    c1, c2 = ("#7c3aed", "#dc2626") if theme == "natal" else ("#7c3aed", "#f59e0b")
    h = ""
    if photo:
        h += (f'<div class="a" style="left:-120px;top:-120px;width:1320px;height:2160px;overflow:hidden" data-layout-allow-overflow>'
              f'<img src="assets/{photo}" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;filter:blur(46px) brightness(.4) saturate(1.3)" data-layout-allow-overflow alt=""></div>')
    h += '<div class="stripes" data-layout-allow-overflow></div>'
    h += f'<div class="blob" data-kb="1,1.3,0,0,-90,60" data-layout-allow-overflow style="left:560px;top:-200px;width:700px;height:700px;background:{c1}"></div>'
    h += f'<div class="blob" data-kb="1,1.25,0,0,70,-60" data-layout-allow-overflow style="left:-300px;top:1250px;width:760px;height:760px;background:{c2};opacity:.38"></div>'
    return h


def counter_price(span, to, t, dur):
    return (f'(function(){{var o={{v:0}},el=document.getElementById("{span}");tl.to(o,{{v:{to},duration:{dur},ease:"power3.out",'
            f'onUpdate:function(){{el.textContent=Math.round(o.v).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,"\\u202f")}}}},{t});}})();')


def burst(gid, cx, cy, t, R=230, n=14):
    cols = ["#fde68a", "#c4b5fd", "#ffffff", "#f59e0b"]
    html = "".join(f'<i class="fwp" id="fw{gid}-{k}" style="left:{cx}px;top:{cy}px;color:{cols[k % 4]};background:{cols[k % 4]}"></i>' for k in range(n))
    import math
    js = "".join(f'tl.fromTo("#fw{gid}-{k}",{{x:0,y:0,opacity:1,scale:1}},{{x:{round(math.cos(2*math.pi*k/n)*R)},y:{round(math.sin(2*math.pi*k/n)*R+50)},opacity:0,scale:.25,immediateRender:false,duration:1.15,ease:"power2.out"}},{t});' for k in range(n))
    return html, js


def overlay(theme, extra=""):
    r = random.Random(2026)
    fl = "".join(f'<i class="snow" id="sn{k}" style="left:{r.randint(0, 1070)}px;top:0;width:{(sz := r.choice([6, 8, 10, 14]))}px;height:{sz}px"></i>' for k in range(34))
    js = "".join(f'tl.fromTo("#sn{k}",{{y:{r.randint(-2600, 1900)},x:0}},{{y:"+={r.randint(2600, 5200)}",x:{r.randint(-120, 120)},duration:24,ease:"none",immediateRender:false}},0);' for k in range(34))
    return ('<div class="vig" data-layout-allow-overflow></div>' + fl + extra +
            '<div class="slash" id="slash" data-layout-allow-overflow></div><div class="flash" id="flash"></div>'
            f'<div class="a" style="left:72px;top:252px;z-index:35">{logo(62)}</div>'), js


def story_dir(sid): return OUT / sid


def write_script(sid, lines):
    d = story_dir(sid) / "audio"; d.mkdir(parents=True, exist_ok=True)
    (d / "script.json").write_text(json.dumps(dict(VOZ, scenes=[dict(id=sid, lines=[dict(out=o, text=t) for o, t in lines])]), ensure_ascii=False, indent=1))


# ------------------------------------------------------------ template mensagem
def msg_story(sid, th, bed, pill, emoji, h1, va, ca, hota, h2, sub, vb, cb, hotb, chips, size=150):
    import tokyo
    fx_html, fx_js = "", ""
    s1 = (glow(th) +
          box(72, 376, 936, f'<span class="badge {"prem" if th == "natal" else "vio"}">{pill}</span>', a="pop", d=.1) +
          f'<div class="a" style="left:0;top:470px;width:1080px;height:420px" data-layout-allow-overflow><div class="ring" id="ring" style="top:10px"></div><div class="orb" id="orb" style="top:60px">{emoji}</div></div>' +
          "".join(f'<div class="ttl fest gold" id="h1-{k}" style="top:{920 + k * round(size * 1.0)}px;font-size:{size}px">{t}</div>' for k, t in enumerate(h1)) +
          capline("a", 1424, ca, hota))
    n = len(h1)
    js1 = ("".join(slam(f"#h1-{k}", f"@T0+{0.15 + 0.13 * k:.2f}", "l" if k % 2 == 0 else "r") for k in range(n)) +
           'tl.fromTo("#orb",{scale:.2,rotation:-40,opacity:0},{scale:1,rotation:0,opacity:1,duration:.7,ease:"back.out(1.9)",immediateRender:false},@T0+0.05);'
           'tl.fromTo("#ring",{scale:.6,opacity:.9},{scale:1.5,opacity:0,duration:1.1,repeat:2,ease:"power2.out",immediateRender:false},@T0+0.5);' + shake("s1", "@T0+0.25", 12))
    b1 = ""
    if th == "ano":
        h, j = burst(0, 230, 360, "@T0+0.35"); h2_, j2 = burst(1, 850, 520, "@T0+0.7"); b1 = h + h2_; js1 += j + j2
    s2 = (glow(th) +
          box(72, 430, 936, f'<div class="gl" style="padding:50px 54px"><div class="msgt">{h2}</div><div class="msgs">{sub}</div></div>', a="up", d=.25) +
          box(72, 1010, 936, "".join(f'<span class="chip">{c}</span>' for c in chips), a="up", d=.8) +
          '<div class="a" id="cta" style="left:72px;top:1180px;opacity:0"><span class="cta2">stand365.pt</span></div>' +
          capline("b", 1424, cb, hotb))
    js2 = (transition("@T0") + shake("s2", "@T0+0.05", 12) +
           'tl.fromTo("#cta",{y:60,opacity:0,scale:.85},{y:0,opacity:1,scale:1,duration:.5,ease:"back.out(2)",immediateRender:false},@s:b+0.3);'
           'tl.fromTo("#cta span",{boxShadow:"0 0 0 0 rgba(253,230,138,.9)"},{boxShadow:"0 0 0 36px rgba(253,230,138,0)",duration:.8,repeat:2,ease:"power2.out",immediateRender:false},@s:b+0.9);')
    ex = b1
    if th == "ano":
        h, j = burst(2, 540, 330, "@T0+0.4"); ex += h; js2 += j
    ov, gjs = overlay(th, ex)
    write_script(sid, [("a", va), ("b", vb)])
    (story_dir(sid)).mkdir(parents=True, exist_ok=True); (story_dir(sid) / "style.txt").write_text(bed)
    fw = ("firework", .6) if th == "ano" else ("sparkle", .5)
    sc1 = dict(id="a", min=3.2, bg="bgd", html=s1, js=_ir(js1), lines=["a"], lead=.5, gap=.25, tail=.35,
               sfx=[(0.0, "hit", .5), (0.2, "whoosh", .35), (0.35, fw[0], fw[1]), (0.7, "bell" if th == "natal" else "firework", .5)])
    sc2 = dict(id="b", min=3.6, bg="bgd", html=s2, js=_ir(js2), lines=["b"], lead=.4, gap=.25, tail=.9,
               sfx=[(-0.25, "whoosh", .4), (0.4, fw[0], fw[1]), ("s:b+0.3", "ding", .45)])
    return dict(id=f"stand365-{sid}", dir=f"natal-2026/{sid}", title=sid, css=CSS, assets={}, overlay=ov, globaljs=gjs, scenes=[sc1, sc2])


# ------------------------------------------------------------ template carro
def car_story(sid, th, bed, pill, car_id, va_extra, photos=("p0", "p1")):
    c = CARROS[car_id]; D = DAD / str(car_id)
    name = f'{c["make"]} {c["model"]}'; model_up = c["model"].upper(); make_up = c["make"].upper()
    ms = 124 if len(model_up) <= 10 else max(64, int(124 * 10 / len(model_up)))
    mk = 160 if len(make_up) <= 9 else max(80, int(160 * 9 / len(make_up)))
    phon = va_extra  # (texto falado do gancho)
    km, hp, pr = c["km"], c["hp"], c["price"]
    cap_a = f'{name} · {c["year"]}'
    voz_a = phon
    voz_b = f'Tem {num(km)} quilómetros{f" e {num(hp)} cavalos" if hp else ""}. Por {num(pr)} euros. Vê em stand três seis cinco ponto pê tê.'
    cap_b = f'{fmt(km)} km{f" · {hp} cv" if hp else ""}. {fmt(pr)} €. Vê em stand365.pt'
    assets = {"p0.jpg": D / f"{photos[0]}.jpg", "p1.jpg": D / f"{photos[1]}.jpg"}
    s1 = (glow(th, "p0.jpg") +
          box(72, 376, 936, f'<span class="badge {"prem" if th == "natal" else "vio"}">{pill}</span>', a="pop", d=.1) +
          f'<div class="ttl fest" id="t1" style="top:470px;font-size:{mk}px">{make_up}</div>'
          f'<div class="ttl fest gold" id="t2" style="top:{470 + int(mk * 1.02)}px;font-size:{ms}px">{model_up}</div>' +
          '<div class="frame" style="left:72px;top:830px;width:936px;height:570px" data-a="rise" data-d=".5">'
          '<img src="assets/p0.jpg" data-kb="1.0,1.16,0,0,-30,-10" data-layout-allow-overflow alt=""></div>' +
          capline("a", 1424, cap_a, set(name.split()[:2])))
    js1 = slam("#t1", "@T0+0.12", "l") + slam("#t2", "@T0+0.28", "r") + shake("s1", "@T0+0.4", 14)
    s2 = (glow(th, "p1.jpg") +
          box(72, 376, 936, f'<span class="badge dk">{name} · {c["year"]}</span>', a="pop", d=.1) +
          '<div class="frame" style="left:72px;top:470px;width:936px;height:520px" data-a="rise" data-d=".2">'
          '<img src="assets/p1.jpg" data-kb="1.0,1.15,0,0,-26,0" data-layout-allow-overflow alt=""></div>' +
          '<div class="a" id="price" style="left:60px;top:1010px;width:960px;opacity:0"><div class="pricex"><span id="pv">0</span> €</div></div>' +
          box(72, 1236, 936, "".join(f'<span class="chip" style="font-size:32px;padding:18px 24px">{x}</span>' for x in
                                      [str(c["year"]), f"{fmt(km)} km", c["fuel_label"]] + ([f"{hp} cv"] if hp else [])), a="up", d=.9) +
          capline("b", 1424, cap_b, {str(fmt(pr)).split()[0], "000"} if pr >= 1000 else set()))
    js2 = (transition("@T0") +
           'tl.fromTo("#price",{scale:1.8,opacity:0,y:-30},{scale:1,opacity:1,y:0,duration:.4,ease:"expo.out",immediateRender:false},@s:b+0.0);' +
           counter_price("pv", pr, "@s:b+0.0", 1.0) + shake("s2", "@s:b+1.0", 18))
    ex = ""
    if th == "ano":
        h, j = burst(0, 850, 560, "@T0+0.5"); ex = h; js2 += j
    ov, gjs = overlay(th, ex)
    write_script(sid, [("a", voz_a), ("b", voz_b)])
    story_dir(sid).mkdir(parents=True, exist_ok=True); (story_dir(sid) / "style.txt").write_text(bed)
    sc1 = dict(id="a", min=3.4, bg="bgd", html=s1, js=_ir(js1), lines=["a"], lead=.5, gap=.25, tail=.35,
               sfx=[(0.0, "screech", .45), (0.12, "hit", .5), (0.28, "whoosh", .3), (0.5, "bell", .4)])
    sc2 = dict(id="b", min=4.2, bg="bgd", html=s2, js=_ir(js2), lines=["b"], lead=.4, gap=.25, tail=.9,
               sfx=[(-0.25, "whoosh", .4), ("s:b", "rev", .35), ("s:b+1.0", "hit", .7), ("s:b+1.15", "ding", .4)] + ([("s:b+0.5", "firework", .45)] if th == "ano" else [("s:b+1.2", "sparkle", .4)]))
    return dict(id=f"stand365-{sid}", dir=f"natal-2026/{sid}", title=sid, css=CSS, assets=assets, overlay=ov, globaljs=gjs, scenes=[sc1, sc2])


# ------------------------------------------------------------ calendario: (id, builder, args)
H = lambda *w: set(w)
M = msg_story
LIST = [
    # dia 21
    ("d21-a-natal-faltam4", lambda i: M(i, "natal", "jingle", "Natal 2026", "🎄", ["FALTAM", "4 DIAS"], "Faltam quatro dias para o Natal.", "Faltam 4 dias para o Natal.", H("4", "Natal."),
        "Já pensaste no presente?", "Há presentes que se guardam numa garagem.", "Já pensaste no presente? Há presentes que se guardam numa garagem. Espreita em stand três seis cinco ponto pê tê.", "Já pensaste no presente? Vê em stand365.pt", H("presente?"), ["Carros", "Peças", "Serviços"])),
    ("d21-b-carro-roma", lambda i: car_story(i, "natal", "merry", "🎁 Presente de sonho", 4259, "Um presente de sonho: Ferrari Roma Spider, de dois mil e vinte e cinco.")),
    # dia 22
    ("d22-a-natal-testdrive", lambda i: M(i, "natal", "merry", "Dica de Natal", "🎁", ["TEST DRIVE", "ANTES DE", "COMPRAR"], "Dica de Natal: antes de comprar, faz sempre test drive.", "Dica de Natal: antes de comprar, faz sempre test drive.", H("test", "drive."),
        "Vê o carro ao vivo", "Pergunta pela manutenção e pede para ver os documentos.", "Vê o carro ao vivo, pergunta pela manutenção e pede para ver os documentos. Encontra o teu em stand três seis cinco ponto pê tê.", "Encontra o teu em stand365.pt", H("stand365.pt"), ["Test drive", "Manutenção", "Documentos"], size=118)),
    ("d22-b-carro-911-1989", lambda i: car_story(i, "natal", "jingle", "🎁 Clássico para o sapatinho", 4263, "Um clássico para o sapatinho: Pórche novecentos e onze, de mil novecentos e oitenta e nove.")),
    # dia 23
    ("d23-a-natal-faltam2", lambda i: M(i, "natal", "jingle", "Natal 2026", "⏳", ["FALTAM", "2 DIAS"], "Faltam dois dias para o Natal.", "Faltam 2 dias para o Natal.", H("2", "Natal."),
        "Ainda vais a tempo", "Procura, guarda os teus favoritos e fala com o vendedor.", "Ainda vais a tempo. Procura, guarda os teus favoritos e fala com o vendedor, em stand três seis cinco ponto pê tê.", "Ainda vais a tempo. Vê em stand365.pt", H("tempo."), ["Procurar", "Favoritos", "Mensagens"])),
    ("d23-b-carro-mini", lambda i: car_story(i, "natal", "merry", "🎁 Natal a céu aberto", 4271, "Natal a céu aberto: Mini Cooper Cabrio, de dois mil e vinte e três.")),
    # dia 24
    ("d24-a-natal-vespera", lambda i: M(i, "natal", "merry", "Véspera de Natal", "✨", ["BOA", "VÉSPERA"], "Boa véspera de Natal.", "Boa véspera de Natal.", H("véspera"),
        "Boas festas", "A equipa do Stand365 deseja-te uma noite feliz, junto de quem mais gostas.", "A equipa do Stand365 deseja-te uma noite feliz, junto de quem mais gostas.", "Uma noite feliz, junto de quem mais gostas.", H("feliz,"), ["Paz", "Saúde", "Boas estradas"])),
    ("d24-b-carro-i5", lambda i: car_story(i, "natal", "jingle", "🎁 O presente elétrico", 4231, "O presente elétrico: bê ême dáblio i cinco, de dois mil e vinte e cinco.")),
    # dia 25
    ("d25-a-natal-feliznatal", lambda i: M(i, "natal", "jingle", "25 de Dezembro", "🎅", ["FELIZ", "NATAL"], "Feliz Natal!", "Feliz Natal!", H("Feliz", "Natal!"),
        "Feliz Natal de toda a equipa", "Obrigado por estares deste lado. Que 2027 chegue cheio de boas estradas.", "Feliz Natal de toda a equipa do Stand365. Obrigado por estares deste lado.", "Feliz Natal de toda a equipa do Stand365.", H("Feliz", "Natal"), ["🎄", "🎁", "⭐"], size=170)),
    ("d25-b-carro-993", lambda i: car_story(i, "natal", "merry", "🎁 Natal em grande", 4037, "Natal em grande: Pórche novecentos e onze, de mil novecentos e noventa e sete.")),
    # dia 26
    ("d26-a-natal-estrada", lambda i: M(i, "natal", "jingle", "Depois do Natal", "🛣️", ["A ESTRADA", "ESPERA", "POR TI"], "Passou o Natal, a estrada continua à tua espera.", "Passou o Natal, a estrada continua à tua espera.", H("estrada"),
        "Hora de procurar o próximo", "Vê os anúncios mais recentes.", "Está na hora de procurar o próximo carro. Vê os anúncios mais recentes em stand três seis cinco ponto pê tê.", "Vê os anúncios mais recentes em stand365.pt", H("recentes"), ["Novos anúncios", "Pesquisa", "Favoritos"], size=124)),
    ("d26-b-carro-420", lambda i: car_story(i, "natal", "merry", "🎁 Boas festas na estrada", 4180, "Boas festas na estrada: bê ême dáblio quatrocentos e vinte, de dois mil e vinte e um.")),
    # dia 27
    ("d27-a-ano-obrigado", lambda i: M(i, "ano", "auld", "Fim de ano", "🙏", ["OBRIGADO", "2026"], "Obrigado por este ano.", "Obrigado por este ano.", H("Obrigado"),
        "Foi um ano em grande", "Obrigado a quem anunciou, procurou e escolheu o Stand365.", "Obrigado a quem anunciou, procurou e escolheu o Stand365 em dois mil e vinte e seis.", "Obrigado a quem anunciou, procurou e escolheu o Stand365.", H("Obrigado"), ["Anunciantes", "Compradores", "Parceiros"], size=140)),
    ("d27-b-carro-megane", lambda i: car_story(i, "ano", "auld", "🥂 Começa o ano elétrico", 739, "Começa o ano elétrico: Renó Mégane é-téque, de dois mil e vinte e três.")),
    # dia 28
    ("d28-a-ano-resolucao", lambda i: M(i, "ano", "auld", "Resolução 2027", "🎯", ["NOVO ANO,", "NOVO CARRO?"], "Resolução para dois mil e vinte e sete: um carro novo?", "Resolução para 2027: um carro novo?", H("2027:", "carro"),
        "Começa a procurar hoje", "Define o orçamento e guarda os teus favoritos.", "Começa a procurar hoje. Define o orçamento e guarda os teus favoritos em stand três seis cinco ponto pê tê.", "Começa a procurar hoje em stand365.pt", H("hoje"), ["Orçamento", "Favoritos", "Pesquisa"], size=130)),
    ("d28-b-carro-e208", lambda i: car_story(i, "ano", "auld", "🥂 Estreia o ano a eletricidade", 4264, "Estreia o ano a eletricidade: Pejô é duzentos e oito, de dois mil e vinte e três.")),
    # dia 29
    ("d29-a-ano-documentos", lambda i: M(i, "ano", "auld", "Dica de fim de ano", "📋", ["CONFIRMA", "OS DOCUMENTOS"], "Dica de fim de ano: confirma os documentos antes de fechar negócio.", "Dica: confirma os documentos antes de fechar negócio.", H("documentos"),
        "Antes de fechar negócio", "Verifica a matrícula, a quilometragem e o historial de manutenção.", "Verifica a matrícula, a quilometragem e o historial de manutenção. Encontra o teu em stand três seis cinco ponto pê tê.", "Verifica matrícula, quilometragem e manutenção.", H("matrícula,"), ["Matrícula", "Quilometragem", "Manutenção"], size=100)),
    ("d29-b-carro-c300de", lambda i: car_story(i, "ano", "auld", "🥂 Entra em 2027 com classe", 815, "Para entrar em dois mil e vinte e sete com classe: Mercedes Classe C trezentos dê é, de dois mil e vinte.")),
    # dia 30
    ("d30-a-ano-falta1", lambda i: M(i, "ano", "auld", "30 de Dezembro", "⏳", ["FALTA", "1 DIA"], "Falta um dia para o fim do ano.", "Falta 1 dia para o fim do ano.", H("1", "dia"),
        "Última curva de 2026", "Aproveita para ver os anúncios com calma.", "A última curva de dois mil e vinte e seis. Aproveita para ver os anúncios com calma, em stand três seis cinco ponto pê tê.", "Vê os anúncios com calma em stand365.pt", H("calma"), ["Anúncios", "Peças", "Eventos"])),
    ("d30-b-carro-eqb", lambda i: car_story(i, "ano", "auld", "🥂 Último negócio do ano?", 4230, "Último negócio do ano? Mercedes é quê bê, de dois mil e vinte e três.", photos=("p0", "p2"))),
    # dia 31
    ("d31-a-ano-ultimodia", lambda i: M(i, "ano", "auld", "31 de Dezembro", "🥂", ["ÚLTIMO", "DIA DO ANO"], "Hoje é o último dia do ano.", "Hoje é o último dia do ano.", H("último", "ano."),
        "Balanço feito", "Amanhã começa uma estrada nova.", "Hoje é o último dia do ano. Amanhã começa uma estrada nova. Boas entradas!", "Amanhã começa uma estrada nova.", H("nova."), ["Obrigado", "Boas entradas", "2027"], size=140)),
    ("d31-b-ano-felizanonovo", lambda i: M(i, "ano", "auld", "Feliz Ano Novo", "🎆", ["FELIZ", "2027"], "Feliz Ano Novo!", "Feliz Ano Novo!", H("Feliz", "Novo!"),
        "Boas estradas em 2027", "Saúde, paz e muitos quilómetros felizes. Do Stand365, com um abraço.", "Feliz Ano Novo! Saúde, paz e muitos quilómetros felizes. Do Stand365, com um abraço.", "Saúde, paz e muitos quilómetros felizes.", H("felizes."), ["Saúde", "Paz", "Boas estradas"], size=190)),
]

if __name__ == "__main__":
    want = set(sys.argv[1:])
    for sid, fn in LIST:
        if want and sid not in want: continue
        tot, real = build(fn(sid))
        print(sid, tot, "voz real" if real else "estimado", flush=True)
