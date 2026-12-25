#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 14 — Sair da partida da vitoria ao oponente
Quoridor Online — script.js

Requer: patch-01 a patch-13 ja aplicados, nesta ordem.

SINTOMA:
  O jogador cria a sala, entra na partida, clica no menu
  (btnBackMenu) e volta para o lobby. Ao tentar criar outra
  sala, aparece "Você já tem uma sala aberta."

CAUSA (confirmada no codigo):
  O botao do menu chama goToLobby(), que so limpava o lado
  local (limparOnline + resetAllGameState): parava o
  heartbeat e esquecia a sala. Mas a sala no Firestore
  continuava 'em_andamento', com jogador1 = quem saiu.
  Entao:
  - o oponente so vencia depois de 30s, quando o W.O. por
    desconexao disparava (lastSeen parado);
  - o jogador que saiu nao conseguia criar outra sala,
    porque o patch-13 encontrava a sala antiga ainda aberta.

CORRECAO (1 trecho, em goToLobby()):
  Antes de limpar o lado local, se eu estiver numa partida
  online ainda em andamento (isOnlineMode, salaAtual, e a
  partida nao acabou — G.over falso):
  - se ja tem oponente na sala (G.p2Name nao e 'Aguardando...'),
    finaliza a sala no Firestore com vencedor = o oponente.
    O oponente recebe a vitoria na hora, sem esperar o W.O.
    de 30s, e a sala deixa de contar como aberta;
  - se ainda estava esperando oponente (sem jogador2), apaga
    a sala, pois nao ha vencedor.
  Depois disso, goToLobby() continua como antes.

  Nao finaliza de novo quando a partida ja acabou
  (G.over verdadeiro, vitoria normal ou desistir): nesses
  casos a sala ja esta finalizada e o codigo pula.
  Tambem nao mexe em partida local / contra a IA, pois
  isOnlineMode e falso nesses modos.

USO (no Termux, na pasta do jogo, depois do patch-13):
  python3 patch-14-sair-da-vitoria-oponente.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se o trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD = """    function goToLobby() {
      if (typeof limparOnline === 'function') limparOnline();
      resetAllGameState();"""

NEW = """    function goToLobby() {
      // SAIR DA PARTIDA ONLINE: se eu sair no meio da partida,
      // o oponente vence na hora e a sala e finalizada, para eu
      // poder criar outra sala depois (patch-13 bloqueia sala aberta).
      if (isOnlineMode && salaAtual && !G.over) {
        var _salaSair = salaAtual;
        var _temOponente = G.p2Name && G.p2Name !== 'Aguardando...' && G.p2Name !== 'Player 2';
        if (_temOponente) {
          var _vencSair = (G.meuIndice === 0) ? G.p2Name : G.p1Name;
          db.collection('salas').doc(_salaSair).update({ status: 'finalizada', vencedor: _vencSair }).catch(function(){});
        } else {
          // Ainda esperando oponente: apaga a sala, nao ha vencedor.
          db.collection('salas').doc(_salaSair).delete().catch(function(){});
        }
      }
      if (typeof limparOnline === 'function') limparOnline();
      resetAllGameState();"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-14-sair-da-vitoria-oponente.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    count = text.count(OLD)
    print(f"goToLobby: encontrado {count}x (esperado: 1x)")
    if count != 1:
        print("ABORTADO. Nada foi alterado.")
        print("Confira se o patch-01 a patch-13 ja foram aplicados, nesta ordem.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD, NEW, 1)
    print("Aplicado: sair da partida da vitoria ao oponente")

    target.write_text(text, encoding="utf-8")
    print("Patch-14 aplicado.")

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

    print("Pronto. Teste: crie uma sala, deixe o oponente entrar,")
    print("clique no menu e volte ao lobby. O oponente tem que")
    print("receber a vitoria na hora, e voce tem que conseguir")
    print("criar outra sala sem a mensagem de sala aberta.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
