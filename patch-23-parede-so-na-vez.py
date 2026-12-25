#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 23 — Botoes de parede so na vez do jogador
Quoridor Online — script.js

Requer: patch-01 a patch-22 ja aplicados, nesta ordem.

BUG REPORTADO PELO ALESSANDRO:
  Mesmo sem ser a vez do jogador, ele conseguia clicar nos
  botoes de parede (H / V) e aparecia o indicativo de onde
  colocar a parede. Ele nao conseguia colocar (placeWall ja
  bloqueava), mas via onde podia colocar — o que nao e justo,
  porque so o jogador da vez pode ver as posicoes disponiveis.

CAUSA:
  setMode() tinha guarda para a vez da IA (G.vsIA && G.turn
  === 1), mas nenhuma guarda para o Online: clicar em H ou V
  chamava computeValid() e mostrava as posicoes, mesmo sem
  ser a vez. Alem disso, aplicarEstadoSala() nao limpava o
  modo de parede quando o turno passava para o oponente, entao
  o indicativo podia ficar na tela durante a vez do outro.

CORRECAO (2 pontos):
  A. setMode(): no Online, se nao for a minha vez, entrar no
     modo H ou V e bloqueado com "Aguarde sua vez". Voltar
     para o modo de mover ('move') continua permitido, para
     limpar o indicativo (1x).
  B. aplicarEstadoSala(): quando chega o estado da sala e nao
     e a minha vez, alem de limpar a selecao (patch-08), volta
     o modo para 'move' e limpa as listas de posicoes validas
     de parede, o hover e a selecao (1x).

USO (no Termux, na pasta do jogo, depois do patch-22):
  python3 patch-23-parede-so-na-vez.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---- A. setMode: bloqueia modo parede fora da vez (Online) ----
OLD_A = """    function setMode(m) {
      if (!gameActive || G.over || matchFinished) return;
      if (G.vsIA && G.turn === 1) return;"""
NEW_A = """    function setMode(m) {
      if (!gameActive || G.over || matchFinished) return;
      if (G.vsIA && G.turn === 1) return;
      if (isOnlineMode && !euSouJogadorDaVez() && m !== 'move') { st('Aguarde sua vez'); return; }"""

# ---- B. aplicarEstadoSala: limpa modo parede quando nao e a minha vez ----
# O arquivo do Alessandro tem este bloco duplicado (patch-08 rodado
# duas vezes). O ponto B casa com o bloco duplicado e o troca por
# uma unica linha, ja com a limpeza do modo de parede.
OLD_B = """      // ONLINE: nao mostra os pisos do oponente. Se nao for a minha
      // vez, limpa a selecao antes de redesenhar.
      if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }
      // ONLINE: nao mostra os pisos do oponente. Se nao for a minha
      // vez, limpa a selecao antes de redesenhar.
      if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }"""
NEW_B = """      // ONLINE: nao mostra os pisos do oponente. Se nao for a minha
      // vez, limpa a selecao antes de redesenhar.
      if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; G.mode = 'move'; G.validH = []; G.validV = []; G.hoverNode = null; }"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-23-parede-so-na-vez.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. guarda em setMode: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    c_b = text.count(OLD_B)
    print(f"B. limpar modo parede no estado da sala: encontrado {c_b}x (esperado: 1x)")
    if c_b != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. botoes H/V bloqueados fora da vez no Online")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. indicativo de parede some quando a vez passa")

    target.write_text(text, encoding="utf-8")
    print("Patch-23 aplicado.")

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

    print("Pronto. Teste: no Online, na vez do oponente, toca em H")
    print("ou V. Tem que aparecer 'Aguarde sua vez' e nenhum")
    print("indicativo de parede. Na sua vez, funciona normal.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
