#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 05 — Sessao "ja online em outro dispositivo"
Quoridor Online — script.js

Pode aplicar mesmo sem os patches 01-04; nao depende deles.

SINTOMA:
  Fecha a pagina / recarrega e, ao tentar entrar de novo, diz
  "Esta conta ja esta online em outro dispositivo", mesmo
  sem estar logado em lugar nenhum.

CAUSA (confirmada no codigo):
  1. SESSION_TIMEOUT era 60 MINUTOS (60*60*1000), em 6 lugares:
     - var SESSION_TIMEOUT global (2x)
     - var SESSION_TIMEOUT local no wrapper SESSAO_UNICA_V2
     - checagens hardcoded `lastSeen < 60*60*1000` em 3 wrappers
     O heartbeat atualiza lastSeen a cada 30s, entao a sessao
     ficava "online" por 1 hora depois de fechar.
  2. O delete no beforeunload quase nunca completa: o navegador
     mata a pagina antes da requisicao assincrona do Firestore
     terminar. No celular, beforeunload muitas vezes nem dispara.
     Por isso a sessao ficava no Firestore, e o proximo login
     era bloqueado ate expirar — 60 minutos depois.
  3. deviceId fica no localStorage de cada ORIGEM/navegador.
     Testar no localhost:8000 e depois no web.app (ou Chrome
     e depois no navegador do app) gera deviceId DIFERENTE,
     mesmo sendo o mesmo celular — e o codigo trata como
     "outro dispositivo".

CORRECAO (2 pontos, so na sessao):
  A. SESSION_TIMEOUT: 60 minutos -> 90 SEGUNDOS, nos 6 lugares.
     Heartbeat e 30s, entao 90s = 3 batimentos perdidos = sessao
     morta. Fechar a pagina "desloga" sozinho em no max 90s,
     mesmo que o delete falhe. Login de verdade, com os dois
     lados enviando heartbeat, continua bloqueado.
     Recarregar no MESMO navegador/origem entra na hora, porque
     o deviceId e o mesmo. De outra origem/navegador, espera
     no max 90s.
  B. Adiciona listener `pagehide` (mais confiavel que
     beforeunload no celular) tentando o mesmo delete da sessao.
     E uma tentativa extra — a garantia real e o timeout de 90s.

  Nao muda: login, senha, ranking, nem o jogo. O botao SAIR
  continua sendo o logout imediato e confiavel, porque o delete
  roda com a pagina ainda aberta.

USO (no Termux, na pasta do jogo):
  python3 patch-05-sessao-outro-dispositivo.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

BEFOREUNLOAD_OLD = """window.addEventListener('beforeunload', function () {
    if (currentUser && window.currentUserId) {
        db.collection('sessions').doc(window.currentUserId).delete().catch(function () {});
    }
});"""

BEFOREUNLOAD_NEW = """window.addEventListener('beforeunload', function () {
    if (currentUser && window.currentUserId) {
        db.collection('sessions').doc(window.currentUserId).delete().catch(function () {});
    }
});

// SESSAO: pagehide e mais confiavel que beforeunload no celular.
// O delete assincrono nem sempre completa ao fechar, por isso o
// timeout da sessao foi reduzido para 90s (veja SESSION_TIMEOUT):
// mesmo que o delete falhe, a sessao expira sozinha em 90s.
window.addEventListener('pagehide', function () {
    if (currentUser && window.currentUserId) {
        try { db.collection('sessions').doc(window.currentUserId).delete().catch(function () {}); } catch (e) {}
    }
});"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-05-sessao-outro-dispositivo.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    # A. Timeout 60 min -> 90s, nos 6 lugares
    count_timeout = text.count("60 * 60 * 1000")
    print(f"A. SESSION_TIMEOUT 60min: encontrado {count_timeout}x (esperado: 6x)")
    if count_timeout != 6:
        print("ABORTADO em 'A'. Nada foi alterado.")
        print("Confira se o seu script.js e a versao do GitHub.")
        return 2

    # B. beforeunload
    count_bu = text.count(BEFOREUNLOAD_OLD)
    print(f"B. beforeunload: encontrado {count_bu}x (esperado: 1x)")
    if count_bu != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace("60 * 60 * 1000", "90 * 1000")
    text = text.replace("// 60 minutos", "// 90 segundos")
    text = text.replace("// 60 min", "// 90 segundos")
    print("Aplicado: A. SESSION_TIMEOUT 60min -> 90s (6 lugares)")

    text = text.replace(BEFOREUNLOAD_OLD, BEFOREUNLOAD_NEW, 1)
    print("Aplicado: B. listener pagehide para limpar sessao ao fechar")

    target.write_text(text, encoding="utf-8")
    print("Patch-05 aplicado.")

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

    print("Pronto. Teste: entre, feche a pagina, espere 90 segundos,")
    print("entre de novo no MESMO navegador — tem que entrar na hora,")
    print("sem 'ja online em outro dispositivo'.")
    print("Dica: para deslogar na hora, use o botao SAIR — ele apaga")
    print("a sessao com a pagina aberta, e sempre funciona.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
