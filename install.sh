#!/usr/bin/env bash
# Instala tudo o que a pasta tools/social-video precisa. Idempotente: pode correr-se varias vezes.
# Uso: ./install.sh            instala e valida
#      ./install.sh --smoke    instala, valida e renderiza um story de teste sem voz
set -u
cd "$(dirname "$0")"
HF_VERSION="0.8.138"     # versao validada. Versoes mais novas podem mudar o render.
fail=0; ok(){ echo "  [ok] $*"; }; bad(){ echo "  [FALTA] $*"; fail=1; }
OS="$(uname -s)"
echo "== 1/5 Ferramentas do sistema ($OS)"

have(){ command -v "$1" >/dev/null 2>&1; }
install_hint(){
  case "$OS" in
    Darwin) echo "    brew install $1";;
    Linux)  echo "    sudo apt update && sudo apt install -y $2";;
    *)      echo "    Windows: usa WSL2 (wsl --install -d Ubuntu) e corre este script la dentro.";;
  esac
}

# Node >= 22
if have node && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 22 ]; then ok "node $(node -v)"
else bad "Node 22 ou superior"; case "$OS" in Darwin) echo "    brew install node";; *) echo "    curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt install -y nodejs";; esac; fi
# FFmpeg + ffprobe
if have ffmpeg && have ffprobe; then ok "$(ffmpeg -version | head -1 | cut -d' ' -f1-3)"; else bad "ffmpeg/ffprobe"; install_hint ffmpeg ffmpeg; fi
# Python 3.10-3.13 (3.14+ pode nao ter wheels de numpy/scipy)
PY=""
for c in python3.12 python3.13 python3.11 python3.10 python3; do
  if have "$c"; then v="$($c -c 'import sys;print("%d.%d"%sys.version_info[:2])')"; major="${v%%.*}"; minor="${v##*.}"
    if [ "$major" -eq 3 ] && [ "$minor" -ge 10 ] && [ "$minor" -le 13 ]; then PY="$c"; break; fi
    [ -z "${PYFALLBACK:-}" ] && PYFALLBACK="$c"
  fi
done
if [ -n "$PY" ]; then ok "python $($PY --version 2>&1 | cut -d' ' -f2) ($PY)"
elif [ -n "${PYFALLBACK:-}" ]; then PY="$PYFALLBACK"; echo "  [aviso] so ha $($PY --version); se o pip falhar, instala Python 3.12"; case "$OS" in Darwin) echo "    brew install python@3.12";; *) echo "    sudo apt install -y python3.12 python3.12-venv";; esac
else bad "Python 3.10 a 3.13"; case "$OS" in Darwin) echo "    brew install python@3.12";; *) echo "    sudo apt install -y python3 python3-venv python3-pip";; esac; fi
# libsndfile (necessaria ao soundfile em macOS/Linux)
if [ "$OS" = "Darwin" ]; then (have brew && brew list libsndfile >/dev/null 2>&1) && ok "libsndfile" || echo "  [aviso] se o pip/soundfile falhar: brew install libsndfile"; fi
if [ "$OS" = "Linux" ]; then (ldconfig -p 2>/dev/null | grep -q libsndfile) && ok "libsndfile" || { bad "libsndfile"; echo "    sudo apt install -y libsndfile1"; }; fi
# Browser (o HyperFrames renderiza em Chrome/Chromium headless)
CHROME=0
for b in google-chrome google-chrome-stable chromium chromium-browser; do have "$b" && CHROME=1; done
[ -d "/Applications/Google Chrome.app" ] && CHROME=1
[ "$CHROME" = 1 ] && ok "Chrome/Chromium" || echo "  [aviso] Chrome nao encontrado. O HyperFrames tenta descarregar um Chromium proprio; se o render falhar, instala o Google Chrome."

if [ "$fail" = 1 ]; then echo; echo "Resolve os pontos [FALTA] acima e volta a correr ./install.sh"; exit 1; fi

echo "== 2/5 Ambiente Python (.venv)"
[ -d .venv ] || "$PY" -m venv .venv || { echo "falhou a criar o venv"; exit 1; }
.venv/bin/pip install -q --upgrade pip && .venv/bin/pip install -q -r requirements.txt || { echo "falhou o pip install"; exit 1; }
.venv/bin/python -c "import numpy,scipy,soundfile,PIL;print('  [ok] numpy',numpy.__version__,'scipy',scipy.__version__,'soundfile',soundfile.__version__,'pillow',PIL.__version__)" || { echo "  [FALTA] bibliotecas Python"; exit 1; }

echo "== 3/5 HyperFrames $HF_VERSION"
if have hyperframes && [ "$(hyperframes --version 2>/dev/null | tr -dc '0-9.')" = "$HF_VERSION" ]; then ok "hyperframes $HF_VERSION global"
else
  if npm install -g "hyperframes@$HF_VERSION" >/dev/null 2>&1 && have hyperframes; then ok "hyperframes $(hyperframes --version | tr -dc '0-9.') instalado globalmente"
  else echo "  [aviso] npm -g falhou (permissoes?). Vou usar 'npx hyperframes@$HF_VERSION' (mais lento na 1a vez)."; fi
fi
chmod +x _engine/render.sh install.sh

echo "== 4/5 Chave da voz (opcional)"
if [ -n "${FAL_KEY:-}" ]; then ok "FAL_KEY definida (nao mostrada)"; else echo "  [info] FAL_KEY nao definida: sem voz, os videos saem como 'preview-sem-voz'. Ver README, secao Voz."; fi

echo "== 5/5 Teste"
if [ "${1:-}" = "--smoke" ]; then
  ID=d21-a-natal-faltam4
  .venv/bin/python _engine/xmas.py $ID && ./_engine/render.sh natal-2026/$ID || { echo "  [FALTA] o render de teste falhou"; exit 1; }
  F=$(ls natal-2026/$ID/*.mp4 | head -1)
  echo "  video: $F"; ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height -of csv=p=0 "$F"
  ffmpeg -nostats -i "$F" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
else echo "  corre './install.sh --smoke' para renderizar um video de teste"; fi
echo; echo "Pronto."
