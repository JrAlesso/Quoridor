#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 30 — Login unico ate entre abas: id da aba na sessao
Quoridor Online — script.js

Requer: patch-01 a patch-27 ja aplicados. O patch-28 e
o patch-29 podem estar aplicados ou nao; este patch
aceita os tres valores de SESSION_TIMEOUT (90s, 10 min
ou 60 min) no ponto A.

BUG REPORTADO PELO ALESSANDRO:
  Deploy feito, sessions apagadas no Firestore, abriu o
  site (nao o local), fez login na conta, abriu OUTRA
  ABA e fez login de novo — ENTROU. Login global: da
  para entrar na mesma conta varias vezes ao mesmo
  tempo. Ele quer LOGIN UNICO, como estava no inicio.

CAUSA (confirmada no codigo):
  Duas abas do MESMO navegador compartilham o
  localStorage — e o `deviceId` vem do localStorage.
  Ou seja: as duas abas tem o MESMO deviceId. O
  bloqueio comparava so o deviceId, entao para ele as
  duas abas eram "o mesmo aparelho" e nao havia
  diferenca nenhuma para barrar. O bloqueio por
  aparelho estava certo; faltava distinguir as ABAS.

CORRECAO (5 pontos, no wrapper SESSAO_UNICA_V2, que
e o que realmente roda no login/logout):
  A. Cria um `tabIdAtual`: id unico DA ABA, guardado
     no sessionStorage (que e um por aba: cada aba tem
     o seu, e ele sobrevive ao F5 na mesma aba). Sem
     sessionStorage, gera um id na hora. (1x)
  B. Checagem de login: alem do aparelho, compara o
     tabId. Outra aba (mesmo navegador, mesmo deviceId)
     tem tabId diferente e e BARRADA com "ja esta
     online em outro dispositivo". Sessao antiga sem
     tabId cai para a comparacao por deviceId. (1x)
  C. Ao criar a sessao no login, grava tambem o
     `tabId`. (1x)
  D. O vigia passa a expulsar tambem quando o tabId
     muda (outra aba assumiu), nao so o deviceId. (1x)
  E. Ao criar a sessao no criar-conta, grava tambem
     o `tabId`, para a conta recem-criada ja nascer
     com login unico. (1x)

  O que NAO muda: recarregar a pagina (F5) continua
  funcionando, porque o sessionStorage mantem o mesmo
  tabId na mesma aba; o SAIR continua apagando a
  sessao e liberando na hora; o bloqueio de 60 min
  continua; os sinais continuam escrevendo so o
  lastSeen.

USO (no Termux, na pasta do jogo, depois do patch-27):
  python3 patch-30-login-unico-aba.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

TABID_DEF = """
    // ID UNICO DA ABA: o sessionStorage e um por aba (cada
    // aba tem o seu e ele sobrevive ao F5). Duas abas do
    // mesmo navegador tem o MESMO deviceId (localStorage e
    // compartilhado), entao sem o tabId o bloqueio nao via
    // diferenca nenhuma entre as abas.
    var tabIdAtual = (function () {
        try {
            var _t = sessionStorage.getItem('quoridor_tab_id');
            if (!_t) {
                _t = 'tab_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
                sessionStorage.setItem('quoridor_tab_id', _t);
            }
            return _t;
        } catch (eTab) {
            return 'tab_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
        }
    })();"""

# ---- A. Definicao do tabId (aceita 90s, 10 min ou 60 min) ----
SITES_A = [
    ("A. id unico da aba (SESSION_TIMEOUT 90s)",
     "    var SESSION_TIMEOUT = 90 * 1000; // 90 segundos",
     "    var SESSION_TIMEOUT = 90 * 1000; // 90 segundos" + TABID_DEF),
    ("A. id unico da aba (SESSION_TIMEOUT 10 min)",
     "    var SESSION_TIMEOUT = 10 * 60 * 1000; // 10 minutos",
     "    var SESSION_TIMEOUT = 10 * 60 * 1000; // 10 minutos" + TABID_DEF),
    ("A. id unico da aba (SESSION_TIMEOUT 60 min)",
     "    var SESSION_TIMEOUT = 60 * 60 * 1000; // 60 minutos",
     "    var SESSION_TIMEOUT = 60 * 60 * 1000; // 60 minutos" + TABID_DEF),
]

# ---- B. Checagem de login: compara o tabId ----
OLD_B = """                var recent = (Date.now() - lastSeen) < SESSION_TIMEOUT;
                if (recent && data.deviceId && data.deviceId !== deviceIdAtual) {"""
NEW_B = """                var recent = (Date.now() - lastSeen) < SESSION_TIMEOUT;
                // OUTRO LOGIN: outra aba ou outro aparelho. Duas
                // abas do mesmo navegador tem o MESMO deviceId
                // (localStorage compartilhado), entao compara o
                // tabId (sessionStorage, um por aba). Sessao
                // antiga sem tabId cai para o deviceId.
                var _outroLogin = false;
                if (data.tabId) {
                    _outroLogin = data.tabId !== tabIdAtual;
                } else if (data.deviceId) {
                    _outroLogin = data.deviceId !== deviceIdAtual;
                }
                if (recent && _outroLogin) {"""

# ---- C. Login grava o tabId na sessao ----
OLD_C = """            // Atualiza sessão com este dispositivo
            await sessionRef.set({ deviceId: deviceIdAtual, lastSeen: Date.now() }, { merge: true });"""
NEW_C = """            // Atualiza sessão com este dispositivo e esta aba
            await sessionRef.set({ deviceId: deviceIdAtual, tabId: tabIdAtual, lastSeen: Date.now() }, { merge: true });"""

# ---- D. Vigia expulsa tambem quando o tabId muda ----
OLD_D = "                        if (dVigia.deviceId && dVigia.deviceId !== deviceIdAtual) {"
NEW_D = """                        var _outroVigia = false;
                        if (dVigia.tabId) {
                            _outroVigia = dVigia.tabId !== tabIdAtual;
                        } else if (dVigia.deviceId) {
                            _outroVigia = dVigia.deviceId !== deviceIdAtual;
                        }
                        if (_outroVigia) {"""

# ---- E. Criar-conta grava o tabId na sessao ----
# (o trecho do criar existe 2x; distingue pelo logout com
# vigia do patch-27, que so existe no SESSAO_UNICA_V2)
OLD_E = """                    await db.collection('sessions').doc(uid).set({ deviceId: deviceIdAtual, lastSeen: Date.now() }, { merge: true });
                }
            }
            return ok;
        };
    }

    // Wrapper logoutUser
    if (typeof logoutUser === 'function') {
        var originalLogoutUser = logoutUser;
        logoutUser = async function () {
            // Desliga o vigia antes de apagar, para nao se expulsar."""
NEW_E = """                    await db.collection('sessions').doc(uid).set({ deviceId: deviceIdAtual, tabId: tabIdAtual, lastSeen: Date.now() }, { merge: true });
                }
            }
            return ok;
        };
    }

    // Wrapper logoutUser
    if (typeof logoutUser === 'function') {
        var originalLogoutUser = logoutUser;
        logoutUser = async function () {
            // Desliga o vigia antes de apagar, para nao se expulsar."""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-30-login-unico-aba.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    # Ponto A: aceita um dos tres valores de SESSION_TIMEOUT
    hit_a = None
    for label, old, new in SITES_A:
        c = text.count(old)
        if c == 1:
            hit_a = (label, old, new)
            break
        if c > 1:
            print(f"{label}: encontrado {c}x (esperado: 1x)")
            print(f"ABORTADO em '{label}'. Nada foi alterado.")
            return 2
    if hit_a is None:
        print("A. id unico da aba: SESSION_TIMEOUT nao encontrado (nem 90s, nem 10 min, nem 60 min)")
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2
    print(f"{hit_a[0]}: encontrado 1x (esperado: 1x)")

    checks = [
        ("B. checagem de login compara o tabId", OLD_B, 1),
        ("C. login grava o tabId", OLD_C, 1),
        ("D. vigia expulsa quando o tabId muda", OLD_D, 1),
        ("E. criar-conta grava o tabId", OLD_E, 1),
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

    text = text.replace(hit_a[1], hit_a[2], 1)
    print(f"Aplicado: {hit_a[0]}")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. checagem de login compara o tabId")
    text = text.replace(OLD_C, NEW_C, 1)
    print("Aplicado: C. login grava o tabId")
    text = text.replace(OLD_D, NEW_D, 1)
    print("Aplicado: D. vigia expulsa quando o tabId muda")
    text = text.replace(OLD_E, NEW_E, 1)
    print("Aplicado: E. criar-conta grava o tabId")

    target.write_text(text, encoding="utf-8")
    print("Patch-30 aplicado.")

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
    print("1. Aba 1 logada. Abre OUTRA ABA e tenta entrar na")
    print("   mesma conta: tem que ser barrado com 'ja esta")
    print("   online em outro dispositivo'.")
    print("2. Aperta SAIR na aba 1 e entra na aba 2 na mesma")
    print("   hora: tem que entrar direto.")
    print("3. Aperta F5 na aba 1 (recarregar): continua")
    print("   logado, sem ser barrado por si mesmo.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
