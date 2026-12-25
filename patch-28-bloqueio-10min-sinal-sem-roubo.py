#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 28 — Bloqueio de 10 min + sinal que nao rouba a sessao
Quoridor Online — script.js

Requer: patch-01 a patch-27 ja aplicados, nesta ordem.

BUG REPORTADO PELO ALESSANDRO (confirmado no site no ar):
  Mesmo com o patch-27 no ar (confirmado: o script.js do
  site tem 11.638 linhas e o vigia esta la), ele limpou o
  historico, abriu o site e fez login na mesma conta em
  dois navegadores: DOIS logins ativos. Isso nao pode
  acontecer. Regra dele: apenas UM login por conta; quem
  tentar entrar depois recebe "ja esta logada" e nao
  entra; quem deslogar (SAIR) libera a entrada imediata.

CAUSA (confirmada no codigo):
  1. O bloqueio so barra o segundo login se o primeiro
     mandou sinal ha menos de 90 SEGUNDOS. No celular,
     quando troca de navegador o primeiro fica em segundo
     plano e o navegador pausa os sinais de 30s — em 90s
     a sessao parece abandonada e o segundo entra. O
     vigia do patch-27 so expulsa o primeiro quando ele
     volta para a tela, tarde demais para o teste.
  2. Os sinais de 30s reescrevem o deviceId toda vez.
     Quando o primeiro aparelho volta, o sinal dele
     ROUBAVA a sessao de volta e o vigia expulsava o
     SEGUNDO aparelho (o login novo) em vez do primeiro.

CORRECAO (3 pontos):
  A. Janela do bloqueio de 90s para 10 MINUTOS
     (SESSION_TIMEOUT nas 3 definicoes). Com o sinal a
     cada 30s (ou 1/min em segundo plano), a sessao fica
     fresca por muito mais tempo: trocar de navegador e
     tentar entrar no outro e barrado. So depois de 10
     min sem nenhum sinal (aparelho fechado/morto) o
     segundo pode assumir — e o vigia expulsa o primeiro
     se ele voltar. O SAIR continua liberando na hora,
     porque apaga a sessao. (3x)
  B. Mesma janela de 10 min nas outras duas checagens
     de login (redundantes, mas por coerencia). O limite
     de "sinal no futuro" (90s, contra relogio adiantado)
     NAO muda. (2x)
  C. Os 3 sinais de 30s passam a escrever SO o
     `lastSeen`, sem o `deviceId`. Quem define o dono da
     sessao e o LOGIN; o sinal so mantem a sessao viva.
     Assim o aparelho antigo nunca mais rouba a sessao
     de volta — o login novo sempre vence, e o vigia
     expulsa o antigo. (3x)

USO (no Termux, na pasta do jogo, depois do patch-27):
  python3 patch-28-bloqueio-10min-sinal-sem-roubo.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---- A1. SESSION_TIMEOUT global (linhas 23-24) ----
OLD_A1 = """var deviceId = null;
var SESSION_TIMEOUT = 90 * 1000; // 90 segundos"""
NEW_A1 = """var deviceId = null;
var SESSION_TIMEOUT = 10 * 60 * 1000; // 10 minutos"""

# ---- A2. SESSION_TIMEOUT global (redefinicao, linhas 5737-5738) ----
OLD_A2 = """var deviceId = getDeviceId();
var SESSION_TIMEOUT = 90 * 1000;"""
NEW_A2 = """var deviceId = getDeviceId();
var SESSION_TIMEOUT = 10 * 60 * 1000;"""

# ---- A3. SESSION_TIMEOUT dentro do SESSAO_UNICA_V2 ----
OLD_A3 = "    var SESSION_TIMEOUT = 90 * 1000; // 90 segundos"
NEW_A3 = "    var SESSION_TIMEOUT = 10 * 60 * 1000; // 10 minutos"

# ---- B1. Checagem FIX_SESSAO_SIMPLES ----
OLD_B1 = "                var recent = (Date.now() - lastSeen) < (90 * 1000);"
NEW_B1 = "                var recent = (Date.now() - lastSeen) < (10 * 60 * 1000);"

# ---- B2. Checagem FIX_SESSAO_ANTIGAS ----
OLD_B2 = "                var recent = isValid && (now - lastSeen) < (90 * 1000);"
NEW_B2 = "                var recent = isValid && (now - lastSeen) < (10 * 60 * 1000);"

# ---- C1. updateSessionAlive: so lastSeen ----
OLD_C1 = """function updateSessionAlive() {
    if (currentUser && window.currentUserId) {
        db.collection('sessions').doc(window.currentUserId).set({
            deviceId: deviceId,
            lastSeen: Date.now()
        }, { merge: true }).catch(console.error);
    }
}"""
NEW_C1 = """function updateSessionAlive() {
    if (currentUser && window.currentUserId) {
        // So lastSeen: o dono da sessao e definido no LOGIN.
        // Se o sinal reescrevesse o deviceId, o aparelho
        // antigo roubava a sessao de volta do login novo.
        db.collection('sessions').doc(window.currentUserId).set({
            lastSeen: Date.now()
        }, { merge: true }).catch(console.error);
    }
}"""

# ---- C2. Heartbeat do load: so lastSeen ----
OLD_C2 = """    setInterval(function () {
        if (currentUser && window.currentUserId && firebase.auth().currentUser) {
            db.collection('sessions').doc(window.currentUserId).set({
                deviceId: deviceId,
                lastSeen: Date.now()
            }, { merge: true }).catch(console.error);
        }
    }, 30000);"""
NEW_C2 = """    setInterval(function () {
        if (currentUser && window.currentUserId && firebase.auth().currentUser) {
            // So lastSeen: o dono da sessao e definido no LOGIN.
            db.collection('sessions').doc(window.currentUserId).set({
                lastSeen: Date.now()
            }, { merge: true }).catch(console.error);
        }
    }, 30000);"""

# ---- C3. Heartbeat SESSAO_UNICA_V2: so lastSeen ----
OLD_C3 = """    setInterval(function () {
        if (window.currentUserId && firebase.auth().currentUser) {
            db.collection('sessions').doc(window.currentUserId).set({
                deviceId: deviceIdAtual,
                lastSeen: Date.now()
            }, { merge: true }).catch(function () {});
        }
    }, 30000);"""
NEW_C3 = """    setInterval(function () {
        if (window.currentUserId && firebase.auth().currentUser) {
            // So lastSeen: o dono da sessao e definido no LOGIN.
            db.collection('sessions').doc(window.currentUserId).set({
                lastSeen: Date.now()
            }, { merge: true }).catch(function () {});
        }
    }, 30000);"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-28-bloqueio-10min-sinal-sem-roubo.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    checks = [
        ("A1. SESSION_TIMEOUT global", OLD_A1, 1),
        ("A2. SESSION_TIMEOUT global (2a)", OLD_A2, 1),
        ("A3. SESSION_TIMEOUT SESSAO_UNICA_V2", OLD_A3, 1),
        ("B1. checagem FIX_SESSAO_SIMPLES", OLD_B1, 1),
        ("B2. checagem FIX_SESSAO_ANTIGAS", OLD_B2, 1),
        ("C1. updateSessionAlive so lastSeen", OLD_C1, 1),
        ("C2. heartbeat do load so lastSeen", OLD_C2, 1),
        ("C3. heartbeat SESSAO_UNICA_V2 so lastSeen", OLD_C3, 1),
    ]
    for label, old, expected in checks:
        c = text.count(old)
        print(f"{label}: encontrado {c}x (esperado: {expected}x)")
        if c != expected:
            print(f"ABORTADO em '{label}'. Nada foi alterado.")
            return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A1, NEW_A1, 1)
    print("Aplicado: A1. SESSION_TIMEOUT global 10 min")
    text = text.replace(OLD_A2, NEW_A2, 1)
    print("Aplicado: A2. SESSION_TIMEOUT global (2a) 10 min")
    text = text.replace(OLD_A3, NEW_A3, 1)
    print("Aplicado: A3. SESSION_TIMEOUT SESSAO_UNICA_V2 10 min")
    text = text.replace(OLD_B1, NEW_B1, 1)
    print("Aplicado: B1. checagem FIX_SESSAO_SIMPLES 10 min")
    text = text.replace(OLD_B2, NEW_B2, 1)
    print("Aplicado: B2. checagem FIX_SESSAO_ANTIGAS 10 min")
    text = text.replace(OLD_C1, NEW_C1, 1)
    print("Aplicado: C1. updateSessionAlive so lastSeen")
    text = text.replace(OLD_C2, NEW_C2, 1)
    print("Aplicado: C2. heartbeat do load so lastSeen")
    text = text.replace(OLD_C3, NEW_C3, 1)
    print("Aplicado: C3. heartbeat SESSAO_UNICA_V2 so lastSeen")

    target.write_text(text, encoding="utf-8")
    print("Patch-28 aplicado.")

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

    print("Pronto. Depois do deploy, teste no site:")
    print("1. Navegador A logado. Navegador B tenta entrar na")
    print("   mesma conta: tem que ser barrado com 'ja esta")
    print("   online em outro dispositivo'.")
    print("2. Aperta SAIR no A e entra com o B na mesma hora:")
    print("   tem que entrar direto.")
    print("3. Deixa o A em segundo plano 2 min, entra com o B")
    print("   (agora barrado), volta para o A: o A continua")
    print("   logado, sem ser expulso.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
