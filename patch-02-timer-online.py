#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 02 — Timer volta para 30s no Online
Quoridor Online — script.js

SINTOMA:
  Timer conta 30 -> 29 -> ... -> 21 e volta para 30.
  Nunca chega a 0, ninguem perde por tempo.

CAUSA (confirmada no codigo):
  1. startTimer() sempre fazia currentTime = config.time (30).
  2. updateTimerDisplay() sempre chamava stopTimer() + startTimer().
  3. updateTimerDisplay() e chamado de MUITOS lugares, nao so
     quando o turno muda:
       - updateWallIndicators() -> updateTimerDisplay()
       - setIAThinking(false) -> updateTimerDisplay()
       - doMove()/placeWall() -> updateWallIndicators()
       - aplicarEstadoSala() -> updateWallIndicators()
  4. No Online, aplicarEstadoSala() roda a CADA snapshot do
     Firestore, inclusive quando so o heartbeat (lastSeen, a
     cada 10s) mudou e nenhuma jogada foi feita.
  Resultado: a cada ~9-10s o timer era zerado de novo para 30.

CORRECAO (3 pontos, so no timer):
  A. Guarda o turno do timer em `timerTurno`. So zera o tempo
     quando o turno MUDA. No mesmo turno, mantem o restante.
  B. updateTimerDisplay() so reinicia o timer se o turno mudou
     ou se o timer estava parado. Se ja esta contando esse turno,
     so atualiza o texto na tela e volta, sem parar o intervalo.
  C. Quando o tempo acaba no Online, avisa o oponente no
     Firestore (status finalizada + vencedor). Antes a vitoria
     por tempo ficava so local e o outro lado continuava jogando.

  Nao muda: regras do jogo, IA, login, skins, nem o tempo
  configurado (30/45/60s continua valendo por turno).

USO (no Termux, na pasta do jogo):
  python3 patch-02-timer-online.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado exatamente 1 vez, aborta
  SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# Cada tupla: (nome, trecho_antigo, trecho_novo)
PATCHES = [
    (
        "A. variavel timerTurno",
        "    var timerInterval = null, currentTime = 30, timerRunning = false;",
        "    var timerInterval = null, currentTime = 30, timerRunning = false;\n    var timerTurno = -1; // turno que o timer atual esta contando",
    ),
    (
        "B. updateTimerDisplay so reinicia se o turno mudou",
        "      timerDisplayEl.innerHTML = '<span>' + playerName + '</span><span class=\"tempo\" id=\"timerDisplay\">' + currentTime + '</span>';\n      stopTimer();\n      if (!G.over && gameActive && !matchFinished) startTimer();",
        "      timerDisplayEl.innerHTML = '<span>' + playerName + '</span><span class=\"tempo\" id=\"timerDisplay\">' + currentTime + '</span>';\n      // TIMER ONLINE: so reinicia quando o turno MUDA ou o timer parou.\n      // Antes, qualquer draw/updateWallIndicators/snapshot (inclusive\n      // heartbeat de 10s) reiniciava e voltava currentTime para 30.\n      if (G.turn === timerTurno && timerRunning) return;\n      stopTimer();\n      if (!G.over && gameActive && !matchFinished) startTimer();",
    ),
    (
        "C. startTimer so zera num turno novo",
        "    function startTimer() {\n      stopTimer(); if (G.over || !gameActive || matchFinished) return;\n      currentTime = config.time;",
        "    function startTimer() {\n      stopTimer(); if (G.over || !gameActive || matchFinished) return;\n      // So zera o tempo num turno novo; no mesmo turno mantem o restante.\n      if (timerTurno !== G.turn) {\n        currentTime = config.time;\n        timerTurno = G.turn;\n      }",
    ),
    (
        "D. tempo esgotado no Online avisa o oponente",
        "          var nomeVencedor = vencedor === 0 ? G.p1Name : G.p2Name;\n          showWinOverlay('\u23f0 Tempo esgotado!<span class=\"sub\">' + nomeVencedor + ' vence a rodada!</span>', vencedor);",
        "          var nomeVencedor = vencedor === 0 ? G.p1Name : G.p2Name;\n          // ONLINE: avisa o oponente que o tempo acabou, senao a vitoria\n          // por tempo ficava so local e o outro lado continuava jogando.\n          if (typeof isOnlineMode !== 'undefined' && isOnlineMode && salaAtual) {\n            try { db.collection('salas').doc(salaAtual).update({ status: 'finalizada', vencedor: nomeVencedor }).catch(function(){}); } catch (e) {}\n          }\n          showWinOverlay('\u23f0 Tempo esgotado!<span class=\"sub\">' + nomeVencedor + ' vence a rodada!</span>', vencedor);",
    ),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-02-timer-online.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o seu script.js ja tem o patch-01 aplicado e e a versao do GitHub.")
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
    print("Patch-02 aplicado.")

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

    print("Pronto. Teste: jogue online e deixe o timer contar.")
    print("Ele deve ir 30 -> 21 -> 10 -> 0 sem voltar para 30 no meio,")
    print("e quando zerar, o oponente tambem deve ver a vitoria por tempo.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
