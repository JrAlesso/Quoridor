#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 39 — gira a skin do jogador CERTO para
o meio do tabuleiro (corrige o patch-38)
Quoridor Online — script.js

Requer: patch-01 a patch-38 ja aplicados (o patch-38
tem que estar no arquivo; o script aborta se ele nao
estiver la).

O QUE ACONTECEU:
  O patch-38 girou a skin do jogador 0 — e girou o
  jogador ERRADO. O Alessandro testou e mandou a foto:
  o efeito continuou apontado para baixo, para fora
  do meio. Ele esta certo: tem que girar 180 graus,
  mas no outro jogador.

O ERRO (assumido aqui, sem rodeio):
  Eu assumi que o jogador 0 comeca em CIMA (linha 0)
  e o jogador 1 embaixo (linha 8). No codigo e o
  contrario: `pos: [[8,4],[0,4]]` — o jogador 0
  comeca EMBAIXO (linha 8) e anda para cima, e o
  jogador 1 comeca em CIMA (linha 0) e anda para
  baixo. A meta confirma: `WIN=[0,8]` — o jogador 0
  vence na linha 0 e o jogador 1 na linha 8. Ou seja:
  a skin do jogador 0 (de baixo) ja aponta para o
  meio sem girar, e quem precisa girar 180 graus e
  a skin do jogador 1 (de cima), para apontar para
  baixo, para o meio. Nas duas telas: o tabuleiro do
  convidado e girado 180 graus por CSS, entao o que
  aponta para baixo no codigo aparece para cima na
  tela dele (para o meio), e o que aponta para cima
  no codigo aparece para baixo na tela dele (para o
  meio tambem).

CORRECAO (so troca o jogador do giro, nada mais):
  Onde o patch-38 girava quando `p === 0`, agora
  gira quando `p === 1`. Todo o resto continua igual
  ao patch-38.
  A. Emoji da skin: condicao vira p === 1. (1x)
  B. Bandeira real: condicao vira p === 1. (1x)
  C. Abertura do giro dragao/fogo/coroa/corpo:
     condicao vira p === 1. (4x)
  D. Fechamento do giro: condicao vira p === 1. (4x)

  O que NAO muda: o numero do peao continua girando
  pela tela (rotateText), como antes; nenhum efeito
  circular e nenhuma forma base muda; nada fora da
  orientacao da skin.

USO (no Termux, na pasta do jogo):
  python3 patch-39-skin-jogador-certo.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem
  esperada, aborta SEM alterar nada.
  Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---------- A. Emoji (drawFlagPawn) ----------
OLD_A = """    // PATCH-38: gira so a skin do jogador 0 (peao de cima)
    // para apontar para o meio do tabuleiro; a do jogador 1
    // (peao de baixo) ja aponta para o meio. Antes girava so
    // na tela de quem entrou (rotateText) e o criador via o
    // peao de cima apontado para fora do meio.
    if (p === 0) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

NEW_A = """    // PATCH-39: gira so a skin do jogador 1 (peao de cima)
    // para apontar para o meio do tabuleiro; a do jogador 0
    // (peao de baixo) ja aponta para o meio. O patch-38
    // girava o jogador errado: no codigo o jogador 0 comeca
    // embaixo (linha 8) e o jogador 1 comeca em cima (linha 0).
    if (p === 1) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

# ---------- B. Bandeira real (drawFlagPawnReal) ----------
OLD_B = """        // PATCH-38: igual ao emoji — so o jogador 0 gira,
        // para a bandeira apontar para o meio do tabuleiro.
        if (p === 0) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

NEW_B = """        // PATCH-39: igual ao emoji — so o jogador 1 gira,
        // para a bandeira apontar para o meio do tabuleiro.
        if (p === 1) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

# ---------- C. Abertura do giro (dragao/fogo/coroa/corpo) ----------
OLD_C = """    // PATCH-38: gira so a skin do jogador 0 (peao de cima)
    // para apontar para o meio do tabuleiro; a do jogador 1
    // (peao de baixo) ja aponta para o meio.
    if (p === 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

NEW_C = """    // PATCH-39: gira so a skin do jogador 1 (peao de cima)
    // para apontar para o meio do tabuleiro; a do jogador 0
    // (peao de baixo) ja aponta para o meio.
    if (p === 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

# ---------- D. Fechamento do giro ----------
OLD_D = "    if (p === 0) { ctx.restore(); }"
NEW_D = "    if (p === 1) { ctx.restore(); }"

POINTS = [
    ("A. Emoji da skin (p === 1)", OLD_A, NEW_A, 1),
    ("B. Bandeira real (p === 1)", OLD_B, NEW_B, 1),
    ("C. Abertura do giro dragao/fogo/coroa/corpo", OLD_C, NEW_C, 4),
    ("D. Fechamento do giro", OLD_D, NEW_D, 4),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-39-skin-jogador-certo.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, _new, expected in POINTS:
        c = text.count(old)
        print(f"{name}: encontrado {c}x (esperado: {expected}x)")
        if c != expected:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Dica: este patch precisa do patch-38 aplicado.")
            return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    for name, old, new, _expected in POINTS:
        text = text.replace(old, new)
        print(f"Aplicado: {name}")

    target.write_text(text, encoding="utf-8")
    print("Patch-39 aplicado.")

    try:
        r = subprocess.run(["node", "--check", str(target)],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            print("node --check: OK, sintaxe valida.")
        else:
            print("node --check: FALHOU — restaurando backup.")
            print(r.stderr or r.stdout)
            shutil.copy2(backup, target)
            return 3
    except FileNotFoundError:
        print("node nao encontrado, pulei o --check. Confira no navegador.")
    except Exception as e:
        print(f"Aviso: nao consegui rodar node --check ({e}).")

    print("Pronto. Depois do deploy, teste no site:")
    print("1. Dois celulares, partida online, com a skin")
    print("   Dragao Ancestral em um deles.")
    print("2. Na tela do CRIADOR e na de QUEM ENTROU: o")
    print("   peao de CIMA aponta para BAIXO (meio) e o")
    print("   peao de BAIXO aponta para CIMA (meio).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
