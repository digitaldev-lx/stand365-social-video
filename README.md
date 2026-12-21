# Stand365 Social Video: stories e reels em vídeo

Gera vídeos verticais (1080x1920, 30 fps, H.264 + AAC) para o Instagram e o Facebook do Stand365:
cards, badges, contadores de preço, transições, efeitos sonoros, música e a voz da Barbara (PT-PT).
Tudo corre localmente a partir de HTML + GSAP (HyperFrames), sem modelos de vídeo por IA.

## Instalar com o Claude Code (o caminho recomendado)

1. Clona o repositório (`git clone git@github.com:digitaldev-lx/stand365-social-video.git`) e abre o Claude Code na pasta clonada.
2. Cola este pedido:

> Lê o `README.md` e o `CLAUDE.md` deste repositório e instala tudo o que é preciso para gerar os vídeos neste computador. Corre `./install.sh --smoke`, resolve o que falhar seguindo o README e diz-me no fim o que ficou por fazer (por exemplo a chave da voz). Não faças commits.

O Claude deve terminar com um vídeo `*-preview-sem-voz.mp4` em `natal-2026/d21-a-natal-faltam4/`, com cerca de -14 LUFS.

## Instalar à mão

Requisitos: macOS, Linux ou Windows com **WSL2** (os scripts são bash).

| Peça | Versão | macOS | Ubuntu/Debian (ou WSL2) |
|---|---|---|---|
| Node.js | 22 ou superior | `brew install node` | `curl -fsSL https://deb.nodesource.com/setup_22.x \| sudo -E bash - && sudo apt install -y nodejs` |
| FFmpeg + ffprobe | 6 ou superior | `brew install ffmpeg` | `sudo apt install -y ffmpeg` |
| Python | 3.10 a 3.13 (evitar 3.14+) | `brew install python@3.12` | `sudo apt install -y python3 python3-venv python3-pip` |
| libsndfile | qualquer | `brew install libsndfile` | `sudo apt install -y libsndfile1` |
| Google Chrome ou Chromium | recente | `brew install --cask google-chrome` | `sudo apt install -y chromium` |
| HyperFrames CLI | **0.8.138** | feito pelo `install.sh` | feito pelo `install.sh` |

Depois:

```bash
cd stand365-social-video
./install.sh --smoke
```

O `install.sh` verifica as ferramentas, cria o `.venv` com `numpy scipy soundfile pillow`, instala o HyperFrames 0.8.138 (`npm install -g hyperframes@0.8.138`; se falhar por permissões, o `render.sh` usa `npx`), e com `--smoke` renderiza um story de teste.

Windows: abre o Ubuntu (WSL2), clona o repositório **dentro do WSL** (`~/...`, não em `/mnt/c`, que é lento) e segue os passos de Ubuntu. O Chrome do Windows não serve; instala o Chromium dentro do WSL.

## Como funciona

```
stand365-social-video/
  install.sh            instala e valida tudo
  requirements.txt      dependências Python
  _engine/
    engine.py           build(spec): gera index.html + timeline.json + events.json de um story
    tokyo.py            story de carro com 4 cenas e os helpers de animação (counter, transition, shake, slam)
    xmas.py             gerador dos 22 stories de Natal/Ano Novo (template de mensagem e de carro)
    mix.py              voz + efeitos + música, com ducking de -12 dB sob a voz
    sfx.py              efeitos sonoros sintetizados (tick, whoosh, boom...)
    gen_voice.py        voz Barbara via fal.ai
    render.sh           mix -> loudnorm -14 LUFS -> hyperframes render -> H.264/AAC
    assets/             logo Stand365, gsap.min.js, fontes Inter e Manrope
  natal-2026/
    _dados/carros.json  dados dos 10 carros da campanha de Natal 2026
    LEIAME.md           calendário e avisos da campanha
```

Pastas geradas (não vão para o git): `.venv/`, `_engine/beds/` (músicas em cache, recriam-se sozinhas), `natal-2026/dNN-.../` (cada story), `*.mp4`, `*.wav`.

## Gerar um vídeo

```bash
cd stand365-social-video
# 1) gerar o HTML do story (ids em _engine/xmas.py, lista LIST)
.venv/bin/python _engine/xmas.py d21-a-natal-faltam4
# 2) renderizar (mistura, normaliza, renderiza, codifica)
./_engine/render.sh natal-2026/d21-a-natal-faltam4
```

Saída: `natal-2026/<id>/<id>-final.mp4` (com voz) ou `...-preview-sem-voz.mp4` (sem voz).

Stories de **mensagem** (ids `dNN-a-...`) funcionam logo. Os de **carro** (`dNN-b-...`) precisam das fotos do anúncio em `natal-2026/_dados/<id-do-anuncio>/` (por exemplo `_dados/4259/`). Estas fotos não estão no repositório; descarregam-se do anúncio em stand365.pt/carros.

## Voz (opcional): Barbara, PT-PT

Sem voz o vídeo sai como "preview sem voz", útil para testar tudo sem gastar nada.

1. Obtém uma chave API da fal.ai (conta própria, com limite de gasto, ou a que a equipa partilhar por um cofre de segredos).
2. Define-a só no terminal: `export FAL_KEY='...'`. **Nunca em ficheiros do repositório.**
3. Gera as vozes de um story e volta a renderizar:

```bash
python3 _engine/gen_voice.py natal-2026/d21-a-natal-faltam4
./_engine/render.sh natal-2026/d21-a-natal-faltam4
```

Modelo `fal-ai/elevenlabs/tts/eleven-v3`, voz Barbara (`WG4z7mVwYbBsuZ4tvxzm`). Ouve sempre antes de publicar: "Pórche", "Pejô", "Renó", "bê ême dáblio" e "stand três seis cinco ponto pê tê" são grafias fonéticas escolhidas à mão.

## Música e efeitos

Tudo é sintetizado em numpy, sem ficheiros de áudio nem modelos. Não é preciso GPU.
- Camas originais: drift/phonk a 140 BPM, e arranjos de melodias de domínio público (Jingle Bells, We Wish You a Merry Christmas, Auld Lang Syne), escolhidos pelo `style.txt` de cada story (`jingle`, `merry`, `auld`, ou vazio para drift).
- **Não usar música comercial** (Tokyo Drift e afins): a Meta silencia ou bloqueia.
- Faixa própria com licença: `MUSIC_FILE=/caminho/faixa.wav ./_engine/render.sh <pasta>`.

## Identidade visual

- Fundo zinc-950 `#09090b`, violeta nebula `#8b5cf6` / `#6d28d9`, badge Premium âmbar `#f59e0b` para `#f97316`.
- Logo: **`_engine/assets/stand365-logo.png`**. Nunca o `ApplicationLogo.tsx` (é o logo do Laravel por defeito).
- Fontes Inter e Manrope. Respeitar as zonas seguras do Instagram (margem de cerca de 250 px em cima e 340 px em baixo).
- Ritmo: uma mudança visual a cada 2 a 3 s, impactos alinhados com os efeitos sonoros, no máximo 3 tipos de transição por vídeo.
- Neve e fogo de artifício como overlays de época, sem `filter: blur` em muitos elementos.

## Regras de conteúdo

- Não mostrar nem dizer dados pessoais do vendedor (nome, telefone, email).
- Confirmar que o anúncio continua ativo e o preço atual antes de publicar (os anúncios expiram aos 30 dias).
- As fotos dos anúncios podem ter marca do stand ou matrículas legíveis: avaliar antes de publicar.
- Nada é publicado nem agendado sem aprovação do responsável do Stand365.

## Resolução de problemas

| Sintoma | Solução |
|---|---|
| `hyperframes: command not found` | Abrir um terminal novo, ou deixar o `render.sh` usar `npx` (já é o fallback). |
| `EACCES` no `npm install -g` | Configurar o prefixo do npm do utilizador, ou ignorar: o `npx` serve. |
| O render falha por falta de browser | Instalar o Google Chrome/Chromium, ou `npx playwright install chromium`. |
| `ModuleNotFoundError: numpy` | Correr `./install.sh` (cria o `.venv`). O `render.sh` usa `.venv/bin/python` ou a variável `PYTHON`. |
| `sndfile library not found` | Instalar o `libsndfile` (ver tabela). |
| `pip install` falha a compilar numpy/scipy | O Python é demasiado novo: usar 3.12 (`brew install python@3.12`). |
| fal.ai HTTP 401 | `FAL_KEY` vazia ou errada. 403/422: saldo ou parâmetros. |
| Render lento ou sem memória | Fechar o Chrome; testar com menos fps; evitar `filter: blur`. |
| Windows nativo | Usar WSL2. |

Validar um vídeo: `ffprobe` deve mostrar `h264, 1080, 1920`, e `ffmpeg -i x.mp4 -af ebur128 -f null -` cerca de -14 LUFS.
