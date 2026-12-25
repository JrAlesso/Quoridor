#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 06 — Sincronizar configuracao da partida Online
(rodadas, tempo, rodada atual) e corrigir jogador1 da sala
Quoridor Online — script.js

Requer: patch-01, 02, 03 e 04 ja aplicados, nesta ordem.
  (patch-05 e independente, pode estar aplicado ou nao)

SINTOMA (o que voce relatou):
  Quando o timer acaba / alguem vence, com 1 rodada, a partida
  reinicia mesmo assim. O vencedor volta para o lobby, o
  oponente recebe a informacao, mas a partida reinicia.
  "Deve haver sincronizacao."

CAUSA (confirmada no codigo):
  1. config.rounds e config.time eram LOCAIS, cada celular com
     o seu. criarSala() nao guardava rodadas/tempo na sala,
     enviarJogadaOnline() nao mandava, aplicarEstadoSala()
     nao lia. Se o criador configurou 1 rodada e o outro lado
     estava com 3 ou 5 rodadas (de uma partida anterior),
     o outro lado calculava:
       currentRound(1) >= config.rounds(3)? NAO
       scores >= needed(2)? NAO
     e caia em `currentRound++; resetGame();` — reiniciando.
     O vencedor, com 1 rodada, ia para o lobby. O oponente,
     com 3 rodadas, reiniciava. Sem sincronizacao nao tinha
     como os dois terminarem juntos.
  2. O mesmo valia para o tempo: config.time diferente nos
     dois lados fazia o timer sincronizado do patch-03 calcular
     restante diferente.
  3. currentRound tambem nao era sincronizado.
  4. Bonus, ligado ao fim de partida: o botao Criar Sala
     passava o texto do campo "Nome da partida" como jogador1.
     Se voce digitava um nome de sala, jogador1 virava esse
     texto, e nao o seu usuario. Ai o check de ELO
     `G.p1Name === currentUser` falhava para o criador, e ele
     nao ganhava vitoria/ELO/titulo mesmo vencendo.

CORRECAO (4 pontos, so na sincronizacao da partida):
  A. criarSala() guarda `rodadas: config.rounds` e
     `tempo: config.time` na sala. A configuracao do criador
     passa a ser a oficial da partida.
  B. aplicarEstadoSala() le data.rodadas / data.tempo /
     data.rodada e ajusta config.rounds, config.time e
     currentRound no outro lado, e atualiza o placar na tela.
     Sala antiga sem esses campos mantem a configuracao local.
  C. enviarJogadaOnline() manda rodadas/tempo/rodada junto
     com cada jogada, para a sala ficar atualizada mesmo se
     foi criada antes deste patch.
  D. Botao Criar Sala passa `currentUser` como jogador1,
     e nao o texto do campo Nome da partida. A lista de salas
     passa a mostrar o nome do jogador, que e o correto para
     entrar numa partida 1x1, e o ELO/titulo do criador volta
     a funcionar.

  Com A+B+C, os dois lados usam as MESMAS rodadas e o MESMO
  tempo. Com 1 rodada, os dois entram no bloco de FIM no
  showWinOverlay (patch-04), veem os cards de FIM / ELO / XP /
  titulo, e ao clicar FECHAR os dois vao para o lobby,
  sem reiniciar.

  Nao muda: regras, IA, login, skins, valores de ELO/XP.

USO (no Termux, na pasta do jogo, depois do patch-04):
  python3 patch-06-sync-partida.py script.js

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
        "A. criarSala guarda rodadas e tempo",
        "        jogador2: '',\n        status: 'esperando',\n        turno: 0,\n        turnoInicio: Date.now(),",
        "        jogador2: '',\n        status: 'esperando',\n        turno: 0,\n        turnoInicio: Date.now(),\n        rodadas: config.rounds,\n        tempo: config.time,",
    ),
    (
        "B. aplicarEstadoSala sincroniza rodadas/tempo/rodada",
        "      G.turn = typeof data.turno === 'number' ? data.turno : 0;",
        "      // SYNC PARTIDA: a configuracao do criador e a oficial.\n      // Sem isso, um lado podia estar com 1 rodada e o outro com 3,\n      // e o lado com 3 reiniciava a partida em vez de terminar.\n      if (typeof data.rodadas === 'number' && data.rodadas >= 1) config.rounds = data.rodadas;\n      if (typeof data.tempo === 'number' && data.tempo >= 10) config.time = data.tempo;\n      if (typeof data.rodada === 'number' && data.rodada >= 1) currentRound = data.rodada;\n      if (typeof atualizarPlacar === 'function') atualizarPlacar();\n      G.turn = typeof data.turno === 'number' ? data.turno : 0;",
    ),
    (
        "C. enviarJogadaOnline manda rodadas/tempo/rodada",
        "        turno: turno,\n        turnoInicio: Date.now(),\n        placar: scores.slice()\n      };",
        "        turno: turno,\n        turnoInicio: Date.now(),\n        placar: scores.slice(),\n        rodadas: config.rounds,\n        tempo: config.time,\n        rodada: currentRound\n      };",
    ),
    (
        "D. Criar Sala usa currentUser como jogador1",
        "        criarSala(nomeSala, senhaSala);",
        "        criarSala(currentUser, senhaSala);",
    ),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-06-sync-partida.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01, 02, 03 e 04 ja foram aplicados, nesta ordem.")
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
    print("Patch-06 aplicado.")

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

    print("Pronto. Teste: crie uma sala NOVA com 1 rodada, entre com")
    print("o outro celular, venca a partida. Os dois devem ver FIM +")
    print("ELO/XP + titulo se desbloquear, e ao clicar FECHAR os dois")
    print("voltam para o lobby, sem reiniciar. Salas antigas, criadas")
    print("antes deste patch, nao tem rodadas/tempo salvos — crie uma nova.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
