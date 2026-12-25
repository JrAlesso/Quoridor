#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 07 — Visao de primeiro jogador no Online
e placar estatico (sem girar a cada turno)
Quoridor Online — script.js

Requer: patch-01 a patch-06 ja aplicados, nesta ordem.
  (patch-06 e importante aqui: ele corrige jogador1 da sala,
   sem ele G.meuIndice podia ficar errado e o tabuleiro girar
   para o jogador errado.)

SINTOMA:
  No Online, o placar girava levemente a cada turno, igual
  no modo 2 jogadores local. E a visao do tabuleiro nao era
  sempre de primeiro jogador para os dois lados.

CAUSA (confirmada no codigo):
  1. nextTurn() girava o HUD a cada turno, mesmo no Online:
       if (!G.vsIA) {
         game-screen.classList.toggle('p2-active', G.turn === 1);
         hud-wrapper.classList.toggle('rotated', G.turn === 1);
       }
     No CSS, #hud-wrapper.rotated { transform: rotate(180deg) }
     com transition de 0.1s. No modo local 2P isso faz sentido:
     o aparelho passa de um jogador para o outro e o placar
     vira para quem esta jogando. No Online, cada um esta no
     seu proprio celular — o placar nao deve virar nunca.
  2. O tabuleiro ja girava para o jogador 2 no Online, em
     draw(): canvas rotate(180deg) se G.meuIndice === 1, com
     o clique ja invertido em getPos(). Isso da a visao de
     primeiro jogador posicionalmente (seu peao embaixo).
     Mas o numero dentro do peao nao acompanhava: draw() usava
       rotateText = (p === 1 && !G.vsIA)
     ou seja, so o peao 2 tinha o texto girado no canvas.
     Com o CSS girando o canvas inteiro para o jogador 2,
     o resultado na tela ficava trocado: para o jogador 1,
     o "2" do oponente aparecia de cabeca para baixo; para
     o jogador 2, o "1" do oponente aparecia de cabeca para
     baixo. A visao de primeiro jogador tem que valer tambem
     para o texto: cada um deve ler os dois numeros direitos
     na sua propria tela.

CORRECAO (2 pontos, so na visao Online):
  A. nextTurn(): nao gira o HUD no Online. A condicao passa
     a ser `if (!G.vsIA && !isOnlineMode)`. No Online, cai
     no else, que REMOVE p2-active e rotated — placar estatico.
     No modo local 2P e vs IA, nada muda.
  B. draw(): rotateText passa a ser por ESPECTADOR no Online,
     e nao por peao:
       Online, meuIndice 1: rotateText = true para os 2 peoes
         (canvas gira 180 + CSS gira 180 = texto direito na tela)
       Online, meuIndice 0: rotateText = false para os 2 peoes
         (sem CSS, texto direito na tela)
       Local / vs IA: mantem o comportamento antigo
         (so o peao 2 com texto girado).
     O tabuleiro em si nao muda: jogador 2 continua com o
     canvas girado 180 em draw(), e o clique continua invertido
     em getPos(). So o texto e o placar ficam certos.

  Nao muda: regras, IA, login, timer, placar, ELO, nem o
  modo local 2P.

USO (no Termux, na pasta do jogo, depois do patch-06):
  python3 patch-07-visao-primeiro-jogador.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado exatamente 1 vez, aborta
  SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

PATCHES = [
    (
        "A. nextTurn nao gira o HUD no Online",
        "      if (!G.vsIA) {\n        document.getElementById('game-screen').classList.toggle('p2-active', G.turn === 1);\n        document.getElementById('hud-wrapper').classList.toggle('rotated', G.turn === 1);",
        "      // ONLINE: placar estatico. No modo local 2P o HUD vira para\n      // quem esta jogando; no Online cada um esta no seu celular,\n      // entao girar o placar a cada turno so causava o 'giro'.\n      if (!G.vsIA && !isOnlineMode) {\n        document.getElementById('game-screen').classList.toggle('p2-active', G.turn === 1);\n        document.getElementById('hud-wrapper').classList.toggle('rotated', G.turn === 1);",
    ),
    (
        "B. rotateText por espectador no Online",
        "        var rotateText = (p === 1 && !G.vsIA);",
        "        var rotateText = (typeof isOnlineMode !== 'undefined' && isOnlineMode) ? (G.meuIndice === 1) : (p === 1 && !G.vsIA);",
    ),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-07-visao-primeiro-jogador.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01 a patch-06 ja foram aplicados, nesta ordem.")
            return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    for name, old, new in PATCHES:
        text = text.replace(old, new, 1)
        print(f"Aplicado: {name}")

    target.write_text(text, encoding="utf-8")
    print("Patch-07 aplicado.")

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

    print("Pronto. Teste: jogue online com 2 celulares.")
    print("Os dois devem ver o proprio peao embaixo (visao de primeiro")
    print("jogador), os numeros 1 e 2 direitos na tela, e o placar")
    print("parado, sem girar quando o turno muda.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
