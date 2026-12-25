#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 04 — Fim de partida no Online: nao reinicia,
ambos veem vitoria/titulos e voltam para o lobby
Quoridor Online — script.js

Requer: patch-01, patch-02 e patch-03 ja aplicados, nesta ordem.

SINTOMA:
  Quando a partida acaba/vence (por chegada, por tempo ou W.O.),
  mesmo com 1 rodada configurada, o jogo reinicia uma nova
  rodada em vez de acabar e voltar para o lobby.
  O perdedor nao via as mensagens de vitoria, ELO/XP nem titulos.

CAUSA (confirmada no codigo):
  1. showWinOverlay() decide o vencedor da PARTIDA a partir do
     placar local: scores[0] > scores[1] ? 0 : ... : -1.
     No lado do perdedor, o placar local ainda era [0,0],
     porque aplicarEstadoSala() nunca sincronizava o placar.
     Entao winner ficava -1, o codigo pulava os cards de FIM /
     ELO / titulos e caia no `currentRound++; resetGame();`
     — reiniciando a partida.
     O mesmo acontecia no W.O. e na vitoria por tempo, onde o
     placar local tambem nao tinha sido incrementado.
  2. enviarJogadaOnline() nao mandava o placar, entao o
     oponente nunca sabia o placar real.
  3. goToLobby() nao chamava limparOnline(), entao ao voltar
     para o lobby o onSnapshot, o heartbeat e a sala continuavam
     ativos, e a partida podia ser reaberta.

CORRECAO (3 pontos, so no fim de partida Online):
  A. showWinOverlay(): se o placar esta empatado, usa o vencedor
     da RODADA (parametro `vencedor`, 0 ou 1) como vencedor da
     partida. Assim o perdedor tambem entra no bloco de FIM,
     recebe ELO/XP (-15/+20), titulos e os cards, e clica em
     FECHAR para ir para o lobby — em vez de reiniciar.
  B. enviarJogadaOnline() manda `placar: scores.slice()` e
     aplicarEstadoSala() le data.placar e atualiza o placar
     local. Assim o placar fica igual nos dois lados, rodada
     a rodada, inclusive em partidas de 3 ou 5 rodadas.
  C. goToLobby() chama limparOnline() antes de resetar o estado.
     Assim, ao voltar para o lobby, a sala e encerrada de
     verdade: para o heartbeat, cancela o onSnapshot e limpa
     isOnlineMode/salaAtual.

  Nao muda: regras, IA, login, skins, tempo por turno, nem
  os valores de ELO/XP (+25/-15, +80/+20). Offline / vs IA /
  2P local nao usam placar online nem limparOnline() de forma
  diferente — limparOnline() e seguro quando nao esta online.

USO (no Termux, na pasta do jogo, depois do patch-03):
  python3 patch-04-fim-partida-lobby.py script.js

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
        "A. vencedor da partida usa o vencedor da rodada se o placar empatou",
        "          var winner = scores[0] > scores[1] ? 0 : scores[1] > scores[0] ? 1 : -1;",
        "          var winner = scores[0] > scores[1] ? 0 : scores[1] > scores[0] ? 1 : (typeof vencedor === 'number' && vencedor >= 0 ? vencedor : -1);",
    ),
    (
        "B1. enviarJogadaOnline manda o placar",
        "        turno: turno,\n        turnoInicio: Date.now()\n      };",
        "        turno: turno,\n        turnoInicio: Date.now(),\n        placar: scores.slice()\n      };",
    ),
    (
        "B2. aplicarEstadoSala le o placar",
        "      G.turn = typeof data.turno === 'number' ? data.turno : 0;",
        "      if (data.placar && data.placar.length === 2) { scores = data.placar.slice(); if (typeof atualizarPlacar === 'function') atualizarPlacar(); }\n      G.turn = typeof data.turno === 'number' ? data.turno : 0;",
    ),
    (
        "C. goToLobby limpa o Online antes de voltar",
        "    function goToLobby() {\n      resetAllGameState();",
        "    function goToLobby() {\n      if (typeof limparOnline === 'function') limparOnline();\n      resetAllGameState();",
    ),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-04-fim-partida-lobby.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01, patch-02 e patch-03 ja foram aplicados, nesta ordem.")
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
    print("Patch-04 aplicado.")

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

    print("Pronto. Teste: jogue online com 1 rodada, venca a partida.")
    print("Os dois devem ver FIM DE JOGO + ELO/XP (+25 vencedor / -15 perdedor),")
    print("titulos se desbloquear, e ao clicar FECHAR os dois voltam para o lobby,")
    print("sem reiniciar uma nova rodada.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
