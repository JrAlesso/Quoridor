#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 33 — SAIR imediato de verdade (limpa por escrita + login le do servidor)
Quoridor Online — script.js

Requer: patch-01 a patch-32 ja aplicados.

REGRA DO ALESSANDRO (08/12/2026, confirmada por ele):
  Quando o player loga, cria-se uma session. Ao apertar
  SAIR, a session DEVE ser limpa na hora — imediato, nem
  1 segundo, sem 60 min pra liberar. Nao importa a aba
  que tente entrar depois: se saiu, o cache e a session
  devem estar limpos e a entrada liberada.

O QUE FOI DESCOBERTO:
  As regras publicadas PERMITEM apagar a sessao
  (allow read, write pro dono — write inclui delete),
  entao as regras NAO sao o problema. Mesmo com o
  patch-32 (delete com confirmacao e retry) no ar, o
  documento continua no Firestore depois do SAIR, e
  uma aba NOVA tambem e barrada. Ou seja: o delete nao
  esta tirando o documento do servidor, e a aba que
  tenta entrar pode estar lendo um dado guardado
  (cache) em vez do servidor.

CORRECAO (5 pontos):
  A. SAIR limpa por ESCRITA (set), nao so por delete:
     no logout efetivo (SESSAO_UNICA_V2), para cada uid,
     ANTES de tentar apagar, grava lastSeen = 0 e limpa
     deviceId/tabId com set + merge. Um set (escrita)
     e o mesmo tipo de operacao que o login usa pra
     CRIAR a sessao — e essa funciona. Com lastSeen = 0,
     NENHUM dos 4 bloqueios de login barra mais
     (todos exigem lastSeen recente). Ou seja: mesmo que
     o delete falhe, a sessao ja esta LIVRE na hora.
     Depois disso, ainda tenta o delete (pra sumir o
     documento), com confirmacao e retry do patch-32.
     (1x)

  B1-B4. Login le a sessao DO SERVIDOR, nao do cache:
     os 4 gets de sessao (nos 4 wrappers de login)
     passam a pedir `get({ source: 'server' })`, com
     volta pro get normal se o servidor falhar (pra nao
     quebrar login offline). Assim, uma aba que guardou
     o documento antigo nunca mais barra um login
     depois do SAIR — ela sempre ve o estado real do
     servidor (livre ou apagado). (1x cada)

  O que NAO muda: login unico continua (uma conta, um
  login); o vigia continua; o limite de 60 min continua
  SO como rede de seguranca pra quando o app e fechado
  SEM apertar SAIR — no caso do SAIR, a liberacao e
  imediata e nao depende dos 60 min.

USO (no Termux, na pasta do jogo, depois do patch-32):
  python3 patch-33-sair-imediato.py script.js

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

# ---------- A. SAIR limpa por escrita (set) + delete ----------
OLD_A = """            var _uidsSair = [];
            if (uid) _uidsSair.push(uid);
            if (_uidAuth && _uidAuth !== uid) _uidsSair.push(_uidAuth);
            for (var _iSair = 0; _iSair < _uidsSair.length; _iSair++) {
                var _docSair = db.collection('sessions').doc(_uidsSair[_iSair]);
                for (var _tentSair = 0; _tentSair < 3; _tentSair++) {
                    try { await _docSair.delete(); } catch (eDelSair) { console.error('SAIR: falha ao apagar sessao (tentativa ' + (_tentSair + 1) + '):', eDelSair); }
                    try {
                        var _confSair = await _docSair.get();
                        if (!_confSair.exists) break;
                    } catch (eConfSair) { break; }
                    await new Promise(function (resSair) { setTimeout(resSair, 500); });
                }
                try {
                    var _finalSair = await _docSair.get();
                    if (_finalSair.exists) console.error('SAIR: sessao NAO foi apagada apos 3 tentativas, uid:', _uidsSair[_iSair]);
                } catch (eFinSair) {}
            }"""

NEW_A = """            var _uidsSair = [];
            if (uid) _uidsSair.push(uid);
            if (_uidAuth && _uidAuth !== uid) _uidsSair.push(_uidAuth);
            for (var _iSair = 0; _iSair < _uidsSair.length; _iSair++) {
                var _docSair = db.collection('sessions').doc(_uidsSair[_iSair]);
                // SAIR IMEDIATO: limpa por ESCRITA (set) antes de
                // tentar apagar. O set e a mesma operacao que o
                // login usa pra CRIAR a sessao (e funciona). Com
                // lastSeen = 0 e sem deviceId/tabId, nenhum dos
                // bloqueios de login barra mais — a sessao fica
                // LIVRE na hora, mesmo que o delete falhe.
                try { await _docSair.set({ lastSeen: 0, deviceId: null, tabId: null }, { merge: true }); } catch (eLimpaSair) { console.error('SAIR: falha ao limpar sessao por escrita:', eLimpaSair); }
                for (var _tentSair = 0; _tentSair < 3; _tentSair++) {
                    try { await _docSair.delete(); } catch (eDelSair) { console.error('SAIR: falha ao apagar sessao (tentativa ' + (_tentSair + 1) + '):', eDelSair); }
                    try {
                        var _confSair = await _docSair.get({ source: 'server' });
                        if (!_confSair.exists) break;
                    } catch (eConfSair) { break; }
                    await new Promise(function (resSair) { setTimeout(resSair, 500); });
                }
                try {
                    var _finalSair = await _docSair.get({ source: 'server' });
                    if (_finalSair.exists) console.error('SAIR: sessao NAO foi apagada apos 3 tentativas, uid:', _uidsSair[_iSair]);
                } catch (eFinSair) {}
            }"""

# ---------- B1. Login 4368: get do servidor ----------
OLD_B1 = """            var uid = (firebase.auth().currentUser && firebase.auth().currentUser.uid) || window.currentUserId;
            if (uid) {
                var sessionRef = db.collection('sessions').doc(uid);
                var snap = await sessionRef.get();"""

NEW_B1 = """            var uid = (firebase.auth().currentUser && firebase.auth().currentUser.uid) || window.currentUserId;
            if (uid) {
                var sessionRef = db.collection('sessions').doc(uid);
                var snap;
                try { snap = await sessionRef.get({ source: 'server' }); } catch (eSrv) { snap = await sessionRef.get(); }"""

# ---------- B2. Login 5499: get do servidor ----------
OLD_B2 = """            var sessionRef = db.collection('sessions').doc(uid);
            var snap = await sessionRef.get();
            if (snap.exists) {
                var data = snap.data() || {};
                var lastSeen = Number(data.lastSeen || 0);"""

NEW_B2 = """            var sessionRef = db.collection('sessions').doc(uid);
            var snap;
            try { snap = await sessionRef.get({ source: 'server' }); } catch (eSrv) { snap = await sessionRef.get(); }
            if (snap.exists) {
                var data = snap.data() || {};
                var lastSeen = Number(data.lastSeen || 0);"""

# ---------- B3. Login 5581: get do servidor ----------
OLD_B3 = """            var sessionRef = db.collection('sessions').doc(uid);
            var snap = await sessionRef.get();
            if (snap.exists) {
                var data = snap.data() || {};
                var lastSeen = Number(data.lastSeen);
                var now = Date.now();"""

NEW_B3 = """            var sessionRef = db.collection('sessions').doc(uid);
            var snap;
            try { snap = await sessionRef.get({ source: 'server' }); } catch (eSrv) { snap = await sessionRef.get(); }
            if (snap.exists) {
                var data = snap.data() || {};
                var lastSeen = Number(data.lastSeen);
                var now = Date.now();"""

# ---------- B4. Login 6100: get do servidor ----------
OLD_B4 = """            var sessionRef = db.collection('sessions').doc(uid);
            var snap = await sessionRef.get();
            if (snap.exists) {
                var data = snap.data() || {};
                var lastSeen = Number(data.lastSeen) || 0;
                var recent = (Date.now() - lastSeen) < SESSION_TIMEOUT;"""

NEW_B4 = """            var sessionRef = db.collection('sessions').doc(uid);
            var snap;
            try { snap = await sessionRef.get({ source: 'server' }); } catch (eSrv) { snap = await sessionRef.get(); }
            if (snap.exists) {
                var data = snap.data() || {};
                var lastSeen = Number(data.lastSeen) || 0;
                var recent = (Date.now() - lastSeen) < SESSION_TIMEOUT;"""

POINTS = [
    ("A. SAIR limpa por escrita (set) + delete", OLD_A, NEW_A),
    ("B1. Login 4368 le do servidor", OLD_B1, NEW_B1),
    ("B2. Login 5499 le do servidor", OLD_B2, NEW_B2),
    ("B3. Login 5581 le do servidor", OLD_B3, NEW_B3),
    ("B4. Login 6100 le do servidor", OLD_B4, NEW_B4),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-33-sair-imediato.py [caminho/script.js]")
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
    print("Patch-33 aplicado.")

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
    print("1. Aba 1 logada. Aba 2 tenta entrar: barrada.")
    print("2. Aperta SAIR na aba 1 e entra na aba 2 NA")
    print("   MESMA HORA: tem que entrar direto, sem")
    print("   esperar nada — nem 1 segundo.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
