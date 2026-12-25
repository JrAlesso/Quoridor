#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 03 — Sincronizar o tempo do timer no Online
Quoridor Online — script.js

Requer: patch-01 e patch-02 ja aplicados.
  patch-01: jogada sincroniza
  patch-02: timer nao volta mais para 30 a cada heartbeat
  patch-03 (este): os dois celulares mostram o MESMO tempo restante

SINTOMA QUE FALTA:
  Depois do patch-02 o timer nao volta mais para 30, mas cada
  celular conta o tempo sozinho, a partir do momento em que
  recebeu a jogada. Com atraso de rede, um pode mostrar 21
  e o outro 19, e o tempo nunca e exatamente o mesmo.

CAUSA:
  Ninguem guardava QUANDO o turno comecou. Cada lado comecava
  a contar do zero quando via a jogada chegar.

CORRECAO (so no Online, 3 pontos):
  A. enviarJogadaOnline() agora manda `turnoInicio: Date.now()`
     junto com turno/posicoes/paredes. E o carimbo de quando
     o novo turno comecou.
  B. criarSala() ja cria a sala com turnoInicio, e entrarSala()
     zera o turnoInicio quando o jogador 2 entra e a partida
     comeca (senao o tempo ja estaria esgotado na hora de entrar).
  C. aplicarEstadoSala() le data.turnoInicio e calcula o tempo
     restante: config.time - segundos desde turnoInicio.
     Assim, a cada snapshot (jogada ou heartbeat), os dois lados
     recalculam o mesmo restante, em vez de cada um contar sozinho.
     Se a sala for antiga e nao tiver turnoInicio, mantem o
     comportamento do patch-02, sem quebrar nada.

  Nao muda: regras, IA, login, skins, nem o tempo configurado.
  Offline / vs IA / 2P local nao usam turnoInicio.

USO (no Termux, na pasta do jogo, depois do patch-02):
  python3 patch-03-timer-sync.py script.js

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
        "A. enviarJogadaOnline manda turnoInicio",
        "      var turno = G.turn;\n      var update = {\n        posicoes: posicoes,\n        paredesH: paredes.paredesH,\n        paredesV: paredes.paredesV,\n        paredesRestantes: paredesRestantes,\n        turno: turno\n      };",
        "      var turno = G.turn;\n      var update = {\n        posicoes: posicoes,\n        paredesH: paredes.paredesH,\n        paredesV: paredes.paredesV,\n        paredesRestantes: paredesRestantes,\n        turno: turno,\n        turnoInicio: Date.now()\n      };",
    ),
    (
        "B1. criarSala ja cria com turnoInicio",
        "        jogador2: '',\n        status: 'esperando',\n        turno: 0,",
        "        jogador2: '',\n        status: 'esperando',\n        turno: 0,\n        turnoInicio: Date.now(),",
    ),
    (
        "B2. entrarSala zera turnoInicio ao comecar",
        "        salaRef.update({ jogador2: nomeJogador, status: 'em_andamento', lastSeen2: Date.now() })",
        "        salaRef.update({ jogador2: nomeJogador, status: 'em_andamento', lastSeen2: Date.now(), turnoInicio: Date.now() })",
    ),
    (
        "C. aplicarEstadoSala calcula o tempo restante",
        "      G.turn = typeof data.turno === 'number' ? data.turno : 0;\n      G.vsIA = false;",
        "      G.turn = typeof data.turno === 'number' ? data.turno : 0;\n      // TIMER SYNC: calcula o restante a partir de quando o turno comecou.\n      // Assim os dois celulares mostram o mesmo tempo, em vez de cada\n      // um contar sozinho. Sem turnoInicio (sala antiga), mantem o patch-02.\n      if (typeof data.turnoInicio === 'number' && data.turnoInicio > 0 && !G.over) {\n        var _passado = Math.floor((Date.now() - data.turnoInicio) / 1000);\n        var _restante = config.time - _passado;\n        if (_restante < 0) _restante = 0;\n        if (_restante > config.time) _restante = config.time;\n        currentTime = _restante;\n        timerTurno = G.turn;\n      }\n      G.vsIA = false;",
    ),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-03-timer-sync.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01 e o patch-02 ja foram aplicados.")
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
    print("Patch-03 aplicado.")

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
    print("Os dois devem mostrar o mesmo tempo restante (21 e 21, nao 21 e 19),")
    print("e o timer nao deve voltar para 30 no meio do turno.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
