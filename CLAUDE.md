# CLAUDE.md

Repositório de geração de stories e reels do Stand365. Lê o `README.md` antes de agir.

## Se te pedirem para instalar
1. Corre `./install.sh --smoke` neste repositório. Se falhar, resolve o ponto indicado seguindo a tabela do README e repete. Não improvises versões: HyperFrames fixo em 0.8.138, Python 3.10 a 3.13.
2. No Windows nativo, para e diz ao utilizador para usar WSL2.
3. No fim reporta: versões instaladas, resultado do smoke test (ficheiro, 1080x1920, loudness) e o que ficou por fazer (normalmente `FAL_KEY`).

## Regras
- A chave `FAL_KEY` só vive em variável de ambiente. Nunca a escrevas num ficheiro, nunca a mostres, nunca a ponhas em comandos que fiquem no histórico partilhado.
- Logo sempre `_engine/assets/stand365-logo.png`, nunca o `ApplicationLogo.tsx`.
- Só música sintetizada ou licenciada. Nunca música comercial.
- Não exponhas nome, telefone ou email do vendedor no vídeo nem na voz.
- Não publiques nem agendes nada sem aprovação explícita do responsável do Stand365 (mostrar plano: formato, legenda, canais, media, data e hora Europe/Lisbon).
- - Nunca faças commits sem pedirem.
- Antes de entregar um vídeo: `ffprobe` (h264, 1080x1920, aac 48 kHz), `ebur128` (cerca de -14 LUFS) e vê uma contact sheet de frames. Se houver voz, o utilizador deve ouvi-la.
- Fotos e saídas geradas estão no `.gitignore`: não as adiciones ao git.
