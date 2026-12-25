#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 34 — fechar aba/navegador libera a sessao
Quoridor Online — script.js

Requer: patch-01 a patch-33 ja aplicados.

REGRA DO ALESSANDRO (09/12/2026):
  Fechar a aba ou o navegador com a conta aberta tem que
  contar como logout: a session deve fechar e liberar a
  entrada imediata no outro navegador/aparelho, como o
  SAIR. Tudo automatizado direto no Firestore, sem
  depender de cache local.

O QUE FOI DESCOBERTO:
  Hoje fechar a aba NAO apaga a sessao com certeza.
  O SAIR e um botao: o jogo apaga a sessao e so depois
  volta pro login, esperando confirmar. Fechar a aba e
  o navegador matando o jogo no meio — muitas vezes sem
  dar tempo de avisar o servidor. O codigo ate tenta
  apagar no fechar (beforeunload/pagehide), mas e um
  delete sem confirmacao, e no celular o navegador mata
  antes de completar. A rede de seguranca era o timeout
  de 60 MINUTOS: fechou sem SAIR, o outro aparelho so
  entrava depois de ate 60 min.

  Imediato 0s no fechar NAO da pra garantir so com
  patch no script.js — nenhum navegador promete rodar
  codigo na hora de fechar, principalmente no celular.
  O que da pra fazer (e o que este patch faz):
  1) tentar limpar na hora do fechar, como o SAIR
     (set lastSeen=0 + delete), e
  2) baixar a rede de seguranca de 60 min para 60 s,
     com o sinal de vida a cada 10 s em vez de 30 s.
  Resultado: fechou a aba, o outro navegador entra em
  ate 60 s — geralmente na hora (quando o delete do
  fechar completa, mais comum no PC), no pior caso
  depois de 60 s, sem precisar apertar nada.

CORRECAO:
  A1-A5. Timeout da sessao 60 min -> 60 s (5 pontos):
     a variavel SESSION_TIMEOUT (3x) e os testes de
     "recente" nos wrappers de login (2x). O teste de
     "lastSeen no futuro" continua em 60 min (e so
     protecao contra relogio adiantado, nao e o
     bloqueio). (1x cada)

  B1-B3. Sinal de vida (heartbeat) 30 s -> 10 s (3x):
     os 3 intervalos que gravam lastSeen passam a
     gravar a cada 10 s, pra sessao ativa nunca ficar
     velha por acidente com o timeout de 60 s. (1x cada)

  C. Fechar aba/navegador limpa como o SAIR:
     beforeunload e pagehide passam a gravar
     lastSeen=0 + deviceId/tabId null (set) ANTES do
     delete — o mesmo truque do patch-33. Mesmo que o
     delete nao complete, o set ja deixa a sessao
     livre. E sem esperar resposta: no fechar nao da
     pra esperar (o navegador mata o jogo). (1x)

  O que NAO muda: login unico continua (uma conta, um
  login); o vigia continua — se um aparelho em segundo
  plano voltar depois que outro assumiu, ele e expulso
  na hora; o SAIR continua imediato (0 s). Nao foi
  usado visibilitychange: aba escondida (trocar de app
  rapidinho) NAO e aba fechada, e nao pode deslogar
  o jogador por isso.

USO (no Termux, na pasta do jogo, depois do patch-33):
  python3 patch-34-fechar-aba-libera.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem
  esperada, aborta SEM alterar nada.
  Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---------- A1. SESSION_TIMEOUT (linha 24) 60 min -> 60 s ----------
OLD_A1 = """var deviceId = null;
var SESSION_TIMEOUT = 60 * 60 * 1000; // 60 minutos"""

NEW_A1 = """var deviceId = null;
var SESSION_TIMEOUT = 60 * 1000; // 60 segundos — fechar a aba libera em ate 60s"""

# ---------- A2. Login 5499: "recente" 60 min -> 60 s ----------
OLD_A2 = """                var lastSeen = Number(data.lastSeen || 0);
                var recent = (Date.now() - lastSeen) < (60 * 60 * 1000);"""

NEW_A2 = """                var lastSeen = Number(data.lastSeen || 0);
                var recent = (Date.now() - lastSeen) < (60 * 1000);"""

# ---------- A3. Login 5581: "recente" 60 min -> 60 s ----------
OLD_A3 = """                var recent = isValid && (now - lastSeen) < (60 * 60 * 1000);"""

NEW_A3 = """                var recent = isValid && (now - lastSeen) < (60 * 1000);"""

# ---------- A4. SESSION_TIMEOUT (login limpo) 60 min -> 60 s ----------
OLD_A4 = """var deviceId = getDeviceId();
var SESSION_TIMEOUT = 60 * 60 * 1000;

async function loginUser(username, password) {"""

NEW_A4 = """var deviceId = getDeviceId();
var SESSION_TIMEOUT = 60 * 1000; // 60 segundos — fechar a aba libera em ate 60s

async function loginUser(username, password) {"""

# ---------- A5. SESSION_TIMEOUT (SESSAO_UNICA_V2) 60 min -> 60 s ----------
OLD_A5 = """    var deviceIdAtual = getDeviceId();
    var SESSION_TIMEOUT = 60 * 60 * 1000; // 60 minutos
    // ID UNICO DA ABA:"""

NEW_A5 = """    var deviceIdAtual = getDeviceId();
    var SESSION_TIMEOUT = 60 * 1000; // 60 segundos — fechar a aba libera em ate 60s
    // ID UNICO DA ABA:"""

# ---------- B1. Heartbeat startSessionAlive 30 s -> 10 s ----------
OLD_B1 = """    sessionUpdateInterval = setInterval(updateSessionAlive, 30000);"""

NEW_B1 = """    sessionUpdateInterval = setInterval(updateSessionAlive, 10000);"""

# ---------- B2. Heartbeat do 'load' 30 s -> 10 s ----------
OLD_B2 = """            db.collection('sessions').doc(window.currentUserId).set({
                lastSeen: Date.now()
            }, { merge: true }).catch(console.error);
        }
    }, 30000);"""

NEW_B2 = """            db.collection('sessions').doc(window.currentUserId).set({
                lastSeen: Date.now()
            }, { merge: true }).catch(console.error);
        }
    }, 10000);"""

# ---------- B3. Heartbeat SESSAO_UNICA_V2 30 s -> 10 s ----------
OLD_B3 = """            db.collection('sessions').doc(window.currentUserId).set({
                lastSeen: Date.now()
            }, { merge: true }).catch(function () {});
        }
    }, 30000);

    console.log('SESSAO_UNICA_V2 ATIVO');"""

NEW_B3 = """            db.collection('sessions').doc(window.currentUserId).set({
                lastSeen: Date.now()
            }, { merge: true }).catch(function () {});
        }
    }, 10000);

    console.log('SESSAO_UNICA_V2 ATIVO');"""

# ---------- C. Fechar aba/navegador limpa como o SAIR ----------
OLD_C = """window.addEventListener('beforeunload', function () {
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

NEW_C = """window.addEventListener('beforeunload', function () {
    if (currentUser && window.currentUserId) {
        try {
            var _docFechar = db.collection('sessions').doc(window.currentUserId);
            _docFechar.set({ lastSeen: 0, deviceId: null, tabId: null }, { merge: true }).catch(function () {});
            _docFechar.delete().catch(function () {});
        } catch (e) {}
    }
});

// SESSAO: pagehide e mais confiavel que beforeunload no celular.
// Fechar a aba/navegador tenta limpar a sessao como o SAIR
// (set lastSeen=0 + delete). Nem sempre completa — o navegador
// pode matar o jogo antes — por isso o timeout e 60s (veja
// SESSION_TIMEOUT): mesmo que o delete falhe, a sessao expira
// sozinha em 60s e o outro aparelho entra.
window.addEventListener('pagehide', function () {
    if (currentUser && window.currentUserId) {
        try {
            var _docFechar2 = db.collection('sessions').doc(window.currentUserId);
            _docFechar2.set({ lastSeen: 0, deviceId: null, tabId: null }, { merge: true }).catch(function () {});
            _docFechar2.delete().catch(function () {});
        } catch (e) {}
    }
});"""

POINTS = [
    ("A1. SESSION_TIMEOUT 60min -> 60s", OLD_A1, NEW_A1),
    ("A2. Login 5499 recente 60min -> 60s", OLD_A2, NEW_A2),
    ("A3. Login 5581 recente 60min -> 60s", OLD_A3, NEW_A3),
    ("A4. SESSION_TIMEOUT login limpo 60min -> 60s", OLD_A4, NEW_A4),
    ("A5. SESSION_TIMEOUT V2 60min -> 60s", OLD_A5, NEW_A5),
    ("B1. Heartbeat startSessionAlive 30s -> 10s", OLD_B1, NEW_B1),
    ("B2. Heartbeat load 30s -> 10s", OLD_B2, NEW_B2),
    ("B3. Heartbeat V2 30s -> 10s", OLD_B3, NEW_B3),
    ("C. Fechar aba limpa como o SAIR", OLD_C, NEW_C),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-34-fechar-aba-libera.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, _new in POINTS:
        c = text.count(old)
        print(f"{name}: encontrado {c}x (esperado: 1x)")
        if c != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    for name, old, new in POINTS:
        text = text.replace(old, new, 1)
        print(f"Aplicado: {name}")

    target.write_text(text, encoding="utf-8")
    print("Patch-34 aplicado.")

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
    print("1. Entra na conta na aba 1. Espera 15s.")
    print("2. Fecha a aba 1 (sem apertar SAIR).")
    print("3. Espera 60s e entra no outro navegador:")
    print("   tem que entrar direto.")
    print("4. Com a conta aberta, o outro navegador")
    print("   continua barrado enquanto a aba 1 esta aberta.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
