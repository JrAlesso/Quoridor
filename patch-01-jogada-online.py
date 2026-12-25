#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirúrgico 01 — Jogada online não sincroniza
Quoridor Online — script.js

CAUSA (confirmada no código):
  doMove() e placeWall() fazem, nesta ordem:
    1. checam euSouJogadorDaVez() ANTES de jogar  (certo)
    2. aplicam a jogada local
    3. chamam nextTurn()  -> G.turn vira pro OPONENTE
    4. chamam enviarJogadaOnline()
  Mas enviarJogadaOnline() checava DE NOVO:
    if (!euSouJogadorDaVez()) return;
  Nesse ponto G.turn já é do oponente, então pra quem jogou
  euSouJogadorDaVez() é false SEMPRE, e a função retornava
  sem nunca chamar salaRef.update().
  Resultado: jogada normal nunca chegava no Firestore.
  Só a jogada da vitória sincronizava, porque checkWin()
  pula o nextTurn() e o turno continua com quem venceu.

CORREÇÃO:
  Remove só essa segunda checagem dentro de enviarJogadaOnline().
  A validação de vez continua existindo, onde deve existir:
  no início de doMove() e de placeWall().
  Nada mais muda: o turno enviado continua sendo G.turn
  depois do nextTurn(), ou seja, a vez do oponente — certo.

USO (no Termux, na pasta do jogo):
  python3 patch-01-jogada-online.py script.js
  # ou, sem argumento, procura ./script.js

  O script faz backup automático: script.js.bak_YYYYMMDD_HHMMSS
  Se não achar o trecho exato 1 vez, aborta SEM alterar nada.
  Se tiver node instalado, roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD = """    function enviarJogadaOnline(jogada) {
      if (!salaAtual || !isOnlineMode) return;
      if (!euSouJogadorDaVez()) return;
"""

NEW = """    function enviarJogadaOnline(jogada) {
      if (!salaAtual || !isOnlineMode) return;
      // NAO checar euSouJogadorDaVez() aqui: doMove/placeWall ja validaram
      // a vez ANTES de jogar, e nextTurn() ja virou o turno pro oponente
      // antes de chamar esta funcao. Checar aqui barrava TODO o envio.
"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-01-jogada-online.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    count = text.count(OLD)
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")
    print(f"Trecho alvo encontrado: {count}x (esperado: 1x)")
    if count != 1:
        print("ABORTADO: trecho nao encontrado exatamente 1 vez. Nada foi alterado.")
        print("Confira se o seu script.js e a versao recebida em 2026-12-06.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD, NEW, 1)
    target.write_text(text, encoding="utf-8")
    print("Patch aplicado: removida a checagem euSouJogadorDaVez() dentro de enviarJogadaOnline().")

    # Verificacao de sintaxe, se node existir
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

    print("Pronto. Teste: crie uma sala, entre com outro celular/conta,")
    print("faca UMA jogada normal (mover o peao) e veja se aparece pro oponente.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
