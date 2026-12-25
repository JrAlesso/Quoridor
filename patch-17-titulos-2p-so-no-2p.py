#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 17 — Titulos de 2 Jogadores so no modo 2 Jogadores
Quoridor Online — script.js

Requer: patch-01 a patch-16 ja aplicados, nesta ordem.

SINTOMA:
  O modo Online esta desbloqueando titulos de "2 Jogadores".
  Esses titulos so devem ser desbloqueados quando a partida
  for jogada no modo "2 Jogadores" (local, no mesmo celular),
  nao no modo Online.

CAUSA (confirmada no codigo):
  No fim da partida (showWinOverlay), a contagem de partidas
  locais e a deteccao de titulos locais usavam so `!G.vsIA`:
    if (!G.vsIA) { stats.localGames++; }
    if (!G.vsIA && LOCAL_GAMES_TITLES) { ... }
  No modo Online, G.vsIA tambem e falso (iniciarJogoOnline
  faz G.vsIA = false), entao cada partida online contava
  como uma partida local e desbloqueava os titulos de 2P.
  O comentario no codigo ate dizia "Modo local", mas a
  condicao nao checava se estava no Online.

CORRECAO (2 pontos):
  A. Deteccao de titulos locais (2x, antes e depois de
     atualizar): so roda se NAO for vs IA E NAO for Online.
  B. Contagem de partidas locais (1x): so incrementa
     stats.localGames se NAO for vs IA E NAO for Online.

  A progressao do Online (partidas, vitorias, ELO, XP,
  historico) NAO muda: ela ja e feita num bloco separado,
  antes, e continua contando. So os titulos de 2 Jogadores
  param de contar partida online.

  Atencao: partidas online ja jogadas antes deste patch ja
  entraram na contagem de localGames e nao sao descontadas
  — o patch para de contar daqui para frente, nao apaga o
  que ja foi desbloqueado.

USO (no Termux, na pasta do jogo, depois do patch-16):
  python3 patch-17-titulos-2p-so-no-2p.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD_IF = "              if (!G.vsIA && typeof LOCAL_GAMES_TITLES !== 'undefined') {"
NEW_IF = "              if (!G.vsIA && !isOnlineMode && typeof LOCAL_GAMES_TITLES !== 'undefined') {"

OLD_INC = """              // Modo local: sem progressão de perfil.
              // Só conta pra títulos específicos (vs IA Expert, 2 Jogadores).
              if (!G.vsIA) {
                stats.localGames = (stats.localGames || 0) + 1;
              }"""
NEW_INC = """              // Modo local: sem progressão de perfil.
              // Só conta pra títulos específicos (vs IA Expert, 2 Jogadores).
              // ONLINE NAO CONTA: titulos de 2 Jogadores so desbloqueiam
              // no modo 2 Jogadores, nao no Online.
              if (!G.vsIA && !isOnlineMode) {
                stats.localGames = (stats.localGames || 0) + 1;
              }"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-17-titulos-2p-so-no-2p.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    count_if = text.count(OLD_IF)
    print(f"A. deteccao de titulos locais: encontrado {count_if}x (esperado: 2x)")
    if count_if != 2:
        print("ABORTADO em 'A'. Nada foi alterado.")
        print("Confira se o patch-01 a patch-16 ja foram aplicados, nesta ordem.")
        return 2

    count_inc = text.count(OLD_INC)
    print(f"B. contagem de partidas locais: encontrado {count_inc}x (esperado: 1x)")
    if count_inc != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_IF, NEW_IF)
    print("Aplicado: A. deteccao de titulos locais so fora do Online (2x)")
    text = text.replace(OLD_INC, NEW_INC, 1)
    print("Aplicado: B. contagem de partidas locais so fora do Online")

    target.write_text(text, encoding="utf-8")
    print("Patch-17 aplicado.")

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

    print("Pronto. Teste: jogue uma partida Online ate o fim.")
    print("Nenhum titulo de 2 Jogadores pode desbloquear. Depois")
    print("jogue uma partida no modo 2 Jogadores: ai sim os")
    print("titulos de 2P contam e desbloqueiam.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
