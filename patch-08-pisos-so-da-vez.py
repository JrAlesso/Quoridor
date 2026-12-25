#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 08 — Pisos de movimento so para o jogador da vez
Quoridor Online — script.js

Requer: patch-01 a patch-07 ja aplicados, nesta ordem.

SINTOMA:
  Quando e a vez do jogador certo, aparecem os pisos em que
  ele pode clicar para avancar. Depois que ele joga, ele
  continua vendo os pisos que o OPONENTE pode clicar.
  Isso nao deve acontecer.

CAUSA (confirmada no codigo):
  1. doMove() e placeWall() faziam, depois de trocar o turno:
       nextTurn();
       if (vsIA...) scheduleIA();
       else { selectPawn(G.pos[G.turn]...); }
     selectPawn() seta G.moves = legalMoves(G.turn) e draw()
     desenha esses pisos. No modo local 2P isso esta certo:
     o proximo jogador esta no mesmo aparelho e vai clicar.
     No Online, o proximo jogador esta em OUTRO celular.
     O jogador que acabou de jogar nao deve ver os pisos
     do oponente — mas o codigo selecionava o peao do
     oponente na tela dele mesmo assim.
  2. aplicarEstadoSala() nao limpava G.moves/G.sel quando
     chegava a jogada do oponente, entao um piso antigo
     podia ficar desenhado.
  3. draw() desenhava G.moves para quem quer que fosse
     G.turn, sem checar se era a vez do espectador no Online.

CORRECAO (3 pontos, so na indicacao de pisos Online):
  A. doMove() e placeWall() (2 lugares, mesmo trecho):
     depois do nextTurn(), se for Online e NAO for a minha
     vez, limpa G.sel/G.moves em vez de chamar selectPawn().
     Se for a minha vez (ou offline / vs IA), mantem o
     selectPawn() de antes.
  B. aplicarEstadoSala(): se for Online e nao for a minha
     vez, limpa G.sel/G.moves antes de redesenhar. Assim
     nenhum piso antigo sobrevive a chegada da jogada do
     oponente.
  C. draw(): garantia extra — se for Online e nao for a
     minha vez, limpa G.sel/G.moves no inicio do desenho.
     Assim, mesmo que algum outro caminho sete os pisos,
     eles nao aparecem na tela de quem nao e a vez.

  Jogou? A indicacao some na hora. So aparece de novo
  quando chega a sua vez (onSnapshot chama selectPawn()
  so se euSouJogadorDaVez(), como ja fazia).

  Nao muda: regras, movimentos validos, IA, modo local 2P
  (la o proximo jogador continua vendo os pisos, porque
  esta no mesmo aparelho), nem o clique nas paredes.

USO (no Termux, na pasta do jogo, depois do patch-07):
  python3 patch-08-pisos-so-da-vez.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# A: 2 ocorrencias (doMove e placeWall) — mesmo trecho, mesma correcao
OLD_A = "        else { selectPawn(G.pos[G.turn][0], G.pos[G.turn][1]); }"
NEW_A = "        else if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }\n        else { selectPawn(G.pos[G.turn][0], G.pos[G.turn][1]); }"

OLD_B = "      if (typeof updateWallIndicators === 'function') updateWallIndicators();\n      if (typeof syncBtn === 'function') syncBtn();"
NEW_B = "      // ONLINE: nao mostra os pisos do oponente. Se nao for a minha\n      // vez, limpa a selecao antes de redesenhar.\n      if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }\n      if (typeof updateWallIndicators === 'function') updateWallIndicators();\n      if (typeof syncBtn === 'function') syncBtn();"

OLD_C = "    function draw() {\n      if (typeof isOnlineMode !== 'undefined' && isOnlineMode) { canvas.style.transform = (G.meuIndice === 1) ? 'rotate(180deg)' : 'none'; }"
NEW_C = "    function draw() {\n      if (typeof isOnlineMode !== 'undefined' && isOnlineMode) { canvas.style.transform = (G.meuIndice === 1) ? 'rotate(180deg)' : 'none'; }\n      // ONLINE: pisos so para o jogador da vez. Se nao for a minha vez,\n      // nao desenha os pisos do oponente, mesmo que G.moves esteja setado.\n      if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.moves = []; G.sel = null; }"

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-08-pisos-so-da-vez.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    count_a = text.count(OLD_A)
    print(f"A. doMove/placeWall selectPawn: encontrado {count_a}x (esperado: 2x)")
    if count_a != 2:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    for name, old in [("B. aplicarEstadoSala limpa pisos", OLD_B), ("C. draw limpa pisos", OLD_C)]:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01 a patch-07 ja foram aplicados, nesta ordem.")
            return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A)
    print("Aplicado: A. doMove/placeWall so seleciona peao se for a minha vez (2x)")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. aplicarEstadoSala limpa pisos se nao for a minha vez")
    text = text.replace(OLD_C, NEW_C, 1)
    print("Aplicado: C. draw limpa pisos se nao for a minha vez")

    target.write_text(text, encoding="utf-8")
    print("Patch-08 aplicado.")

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
    print("Na sua vez, os pisos aparecem. Jogou? Somem na hora, e")
    print("voce nao ve os pisos do oponente. Quando chegar a sua")
    print("vez de novo, os seus pisos aparecem.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
