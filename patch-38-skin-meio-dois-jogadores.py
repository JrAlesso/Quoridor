#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 38 — a skin aponta para o meio do
tabuleiro nos DOIS jogadores (corrige o patch-37)
Quoridor Online — script.js

Requer: patch-01 a patch-37 ja aplicados (o patch-37
tem que estar no arquivo; o script aborta se ele nao
estiver la).

O QUE ACONTECEU:
  O patch-37 girava a skin de volta so na tela de quem
  ENTROU na sala (rotateText). Com ele, o convidado
  passou a ver o dragao certo na tela dele, mas o
  CRIADOR continuou vendo o peao de cima com a skin
  apontada para FORA do meio (para cima, longe do
  centro) — parecia de cabeca para baixo. O Alessandro
  testou e disse que nao resolveu: os DOIS tem que ver
  as chamas apontadas para o meio, com todas as skins.

O QUE FOI DESCOBERTO (no codigo, sem mexer em nada):
  O erro era a regra: girar pela TELA de quem esta
  olhando (rotateText) nao resolve, porque o problema
  e do PEAO, nao da tela. O peao de cima (jogador 0)
  anda para baixo, em direcao ao meio — a skin dele
  tem que apontar para baixo. O peao de baixo
  (jogador 1) anda para cima — a skin dele ja aponta
  para o meio. E isso vale nas DUAS telas: o
  tabuleiro do convidado e girado 180 graus por CSS,
  entao o que aponta para baixo no codigo aparece
  para cima na tela dele (para o meio), e o que
  aponta para cima no codigo aparece para baixo na
  tela dele (para o meio tambem). Ou seja: girar a
  skin do jogador 0 e NAO girar a do jogador 1 deixa
  os dois peoes apontados para o meio nas duas telas.

CORRECAO (so troca a condicao do giro, nada mais):
  Onde o patch-37 girava quando `rotateText` (tela de
  quem entrou), agora gira quando `p === 0` (peao de
  cima, jogador 0). O jogador 1 nao gira — a skin
  dele ja aponta para o meio.
  A. Emoji da skin: condicao vira p === 0. (1x)
  B. Bandeira real: condicao vira p === 0. (1x)
  C. Chamas do dragao, chamas do fogo, coroa e corpo
     do dragao: condicao do giro vira p === 0. (4x)
  D. Fechamento do giro desses quatro: condicao vira
     p === 0. (4x)

  O que NAO muda: o numero do peao continua girando
  pela tela (rotateText), como antes; o criador e o
  convidado veem o mesmo tabuleiro de antes; nenhum
  efeito circular e nenhuma forma base muda; nada fora
  da orientacao da skin.

USO (no Termux, na pasta do jogo):
  python3 patch-38-skin-meio-dois-jogadores.py script.js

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
OLD_A = """    // PATCH-37: no online, o tabuleiro de quem entrou na sala
    // e girado 180deg — o numero gira de volta (rotateText),
    // mas o emoji nao girava e ficava de cabeca para baixo
    // na tela dele. Gira o desenho de volta aqui.
    if (rotateText) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

NEW_A = """    // PATCH-38: gira so a skin do jogador 0 (peao de cima)
    // para apontar para o meio do tabuleiro; a do jogador 1
    // (peao de baixo) ja aponta para o meio. Antes girava so
    // na tela de quem entrou (rotateText) e o criador via o
    // peao de cima apontado para fora do meio.
    if (p === 0) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

# ---------- B. Bandeira real (drawFlagPawnReal) ----------
OLD_B = """        // PATCH-37: igual ao emoji — gira a bandeira (e o numero)
        // de volta quando o tabuleiro esta girado, senao fica de
        // cabeca para baixo na tela de quem entrou na sala.
        if (rotateText) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

NEW_B = """        // PATCH-38: igual ao emoji — so o jogador 0 gira,
        // para a bandeira apontar para o meio do tabuleiro.
        if (p === 0) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

# ---------- C. Abertura do giro (dragao/fogo/coroa/corpo) ----------
OLD_C = """    // PATCH-37: tabuleiro girado — gira o desenho de volta
    // para a skin ficar direita, apontada para o meio.
    if (rotateText) { ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

NEW_C = """    // PATCH-38: gira so a skin do jogador 0 (peao de cima)
    // para apontar para o meio do tabuleiro; a do jogador 1
    // (peao de baixo) ja aponta para o meio.
    if (p === 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }"""

# ---------- D. Fechamento do giro ----------
OLD_D = "    if (rotateText) { ctx.restore(); }"
NEW_D = "    if (p === 0) { ctx.restore(); }"

POINTS = [
    ("A. Emoji da skin (p === 0)", OLD_A, NEW_A, 1),
    ("B. Bandeira real (p === 0)", OLD_B, NEW_B, 1),
    ("C. Abertura do giro dragao/fogo/coroa/corpo", OLD_C, NEW_C, 4),
    ("D. Fechamento do giro", OLD_D, NEW_D, 4),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-38-skin-meio-dois-jogadores.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, _new, expected in POINTS:
        c = text.count(old)
        print(f"{name}: encontrado {c}x (esperado: {expected}x)")
        if c != expected:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            if "37" not in name and c == 0:
                print("Dica: este patch precisa do patch-37 aplicado.")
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
    print("Patch-38 aplicado.")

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
    print("2. Na tela do CRIADOR: o dragao de cima aponta")
    print("   para BAIXO (meio) e o de baixo para CIMA (meio).")
    print("3. Na tela de QUEM ENTROU: igual — os dois")
    print("   dragoes apontados para o meio do tabuleiro.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
