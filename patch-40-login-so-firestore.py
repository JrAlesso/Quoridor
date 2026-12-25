#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 40 — login SO pelo Firestore, zero cache
Quoridor Online — script.js

Requer: patch-01 a patch-39 ja aplicados (o script
aborta se algum trecho nao estiver na contagem esperada).

O QUE ACONTECEU (confirmado no codigo que esta no ar):
  Ao fazer SAIR, as vezes a sessao ficava no Firestore:
  a mesma aba entrava de novo, mas outra aba continuava
  barrada ("ja esta online"). O Alessandro pediu: tudo
  sincronizado no Firestore, nada de cache, nada de login
  por cache; saiu, tem que apagar o cache e deixar o
  login livre, sem vestigio.

AS TRES FALHAS ENCONTRADAS NO CODIGO:
  1. LOGIN POR CACHE (restaurarPerfil): a cada abertura
     do jogo, o perfil era restaurado direto do
     localStorage (nome + uid) sem conferir NADA — nem o
     Auth, nem o Firestore. Outra aba do mesmo navegador
     lia as MESMAS chaves (o localStorage e compartilhado
     entre abas) e passava a se achar logada.
  2. SINAL DE VIDA SEM AUTH (updateSessionAlive): o
     sinal de 10s so pedia nome + uid na memoria. Com o
     perfil restaurado do cache, ele escrevia lastSeen no
     Firestore mesmo com o usuario DESLOGADO — recriando
     a sessao depois do SAIR.
  3. DOIS SINAIS SEM BOTAO DE DESLIGAR: o sinal do
     `load` e o sinal do SESSAO_UNICA_V2 nao guardavam o
     id do intervalo, entao o SAIR nao conseguia para-los.
     Eles continuavam escrevendo lastSeen e recriando a
     sessao entre o apagar e o sair.

CORRECAO (so o login/sessao, nada do jogo):
  A. restaurarPerfil so restaura depois de conferir no
     SERVIDOR: espera o Auth resolver, le sessions/{uid}
     com source 'server' e so restaura se a sessao for
     desta aba (mesmo tabId) ou, para sessoes antigas sem
     tabId, deste aparelho (mesmo deviceId e recente).
     Se nao for, apaga as chaves e nao restaura. (1x)
  B. updateSessionAlive so escreve se o Auth tambem
     estiver logado (antes bastava o cache). (1x)
  C. O sinal do `load` guarda o id em
     window._hbLoadInterval para o SAIR parar ele. (1x)
  D. O sinal do SESSAO_UNICA_V2 guarda o id em
     window._sessaoIntervalV2 para o SAIR parar ele. (1x)
  E. SAIR (wrapper V2) apaga as chaves locais PRIMEIRO e
     para os TRES sinais, antes de apagar a sessao no
     Firestore. (1x)
  F. O vigia (outro aparelho assumiu) para os outros dois
     sinais tambem, alem do que ja parava. (1x)

  O que NAO muda: entrar, jogar, ELO, salas, skins e o
  resto do jogo. Recarregar a pagina na MESMA aba continua
  logado (o tabId e o mesmo e a sessao e confirmada no
  servidor). Abrir em OUTRA aba continua barrado enquanto
  a sessao estiver valendo — e o login unico continua.

USO (no Termux, na pasta do jogo):
  python3 patch-40-login-so-firestore.py script.js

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

# ---------- A. restaurarPerfil so restaura com sessao no servidor ----------
OLD_A = """    function restaurarPerfil() {
        try {
            var nome = localStorage.getItem('quoridor_current_user_name');
            var uid = localStorage.getItem('quoridor_current_user_id');
            if (nome) setCurrentUser(nome);
            if (uid) setUserId(uid);
            if (nome && uid) {
                // Sincroniza se estiver na tela de modos
                var modeScreen = document.getElementById('mode-screen');
                if (modeScreen && modeScreen.classList.contains('active')) {
                    syncUserData();
                }
            }
        } catch (e) {}
    }"""

NEW_A = """    // PATCH-40: LOGIN SO PELO FIRESTORE, ZERO CACHE.
    // Antes o perfil era restaurado direto do localStorage
    // (nome + uid) sem conferir nada — era "login por cache":
    // outra aba do mesmo navegador lia as mesmas chaves e o
    // sinal de vida dela recriava a sessao no Firestore depois
    // do SAIR, deixando a sessao presa. Agora so restaura
    // depois de conferir no SERVIDOR se a sessao existe e e
    // desta aba (mesmo tabId) ou, para sessoes antigas sem
    // tabId, deste aparelho (mesmo deviceId e recente). Se nao
    // for, as chaves sao apagadas e ninguem e restaurado.
    var _restaurarVerificado = false;
    function restaurarPerfil() {
        try {
            var nome = localStorage.getItem('quoridor_current_user_name');
            var uid = localStorage.getItem('quoridor_current_user_id');
            if (!nome || !uid) return;
            if (_restaurarVerificado) return;
            _restaurarVerificado = true;
            // Espera o Auth resolver (ele restaura de forma
            // assincrona) e so entao confere no servidor.
            var _unsubRestaurar = firebase.auth().onAuthStateChanged(function (_uAuth) {
                try { if (_unsubRestaurar) { var _uu = _unsubRestaurar; _unsubRestaurar = null; _uu(); } } catch (eU) {}
                try {
                    if (!_uAuth || _uAuth.uid !== uid) {
                        try {
                            localStorage.removeItem('quoridor_current_user_name');
                            localStorage.removeItem('quoridor_current_user_id');
                            localStorage.removeItem('quoridor_session_user');
                            localStorage.removeItem('quoridor_session_id');
                        } catch (eL) {}
                        return;
                    }
                    var _tabId = null;
                    try { _tabId = sessionStorage.getItem('quoridor_tab_id'); } catch (eT) {}
                    var _devId = null;
                    try { _devId = localStorage.getItem('quoridor_device_id'); } catch (eD) {}
                    db.collection('sessions').doc(uid).get({ source: 'server' }).then(function (_snap) {
                        var _ok = false;
                        if (_snap && _snap.exists) {
                            var _d = _snap.data() || {};
                            // So restaura se a sessao ainda estiver
                            // valida (recente): sessao com lastSeen
                            // zerado ou vencido (60s) nao volta.
                            var _recent = _d.lastSeen && (Date.now() - Number(_d.lastSeen)) < (60 * 1000);
                            if (_d.tabId) {
                                _ok = (_tabId && _d.tabId === _tabId && _recent);
                            } else if (_d.deviceId) {
                                _ok = (_devId && _d.deviceId === _devId && _recent);
                            }
                        }
                        if (_ok) {
                            setCurrentUser(nome);
                            setUserId(uid);
                            var modeScreen = document.getElementById('mode-screen');
                            if (modeScreen && modeScreen.classList.contains('active')) {
                                syncUserData();
                            }
                        } else {
                            try {
                                localStorage.removeItem('quoridor_current_user_name');
                                localStorage.removeItem('quoridor_current_user_id');
                                localStorage.removeItem('quoridor_session_user');
                                localStorage.removeItem('quoridor_session_id');
                            } catch (eL2) {}
                        }
                    }).catch(function () {
                        // Sem rede ou sem permissao: nao restaura
                        // pelo cache. O jogador entra digitando
                        // usuario e senha quando a rede voltar.
                    });
                } catch (e) {}
            });
        } catch (e) {}
    }"""

# ---------- B. updateSessionAlive exige Auth ----------
OLD_B = """function updateSessionAlive() {
    if (currentUser && window.currentUserId) {"""

NEW_B = """function updateSessionAlive() {
    // PATCH-40: so escreve o sinal se o Auth tambem estiver
    // logado. Antes bastava o nome/uid restaurado do cache e o
    // sinal recriava a sessao depois do SAIR.
    if (currentUser && window.currentUserId && firebase.auth().currentUser) {"""

# ---------- C. Sinal do load guarda o id ----------
OLD_C = """window.addEventListener('load', function () {
    setInterval(function () {
        if (currentUser && window.currentUserId && firebase.auth().currentUser) {"""

NEW_C = """window.addEventListener('load', function () {
    // PATCH-40: guarda o id do intervalo para o SAIR poder
    // parar este sinal tambem (antes nao tinha como parar).
    window._hbLoadInterval = setInterval(function () {
        if (currentUser && window.currentUserId && firebase.auth().currentUser) {"""

# ---------- D. Sinal do V2 guarda o id ----------
OLD_D = """    // Mantém sessão viva enquanto logado
    setInterval(function () {"""

NEW_D = """    // Mantém sessão viva enquanto logado
    // PATCH-40: guarda o id do intervalo para o SAIR poder
    // parar este sinal tambem (antes nao tinha como parar).
    window._sessaoIntervalV2 = setInterval(function () {"""

# ---------- E. SAIR apaga chaves e para os 3 sinais antes de apagar a sessao ----------
OLD_E = """            // Trava os sinais de 30s antes do apagar, senao um
            // deles recria a sessao entre o apagar e o sair.
            var uid = window.currentUserId || (firebase.auth().currentUser && firebase.auth().currentUser.uid);
            var _uidAuth = (firebase.auth().currentUser && firebase.auth().currentUser.uid) || null;
            currentUser = null;
            window.currentUserId = null;
            try { if (typeof sessionUpdateInterval !== 'undefined' && sessionUpdateInterval) clearInterval(sessionUpdateInterval); } catch (eIS) {}"""

NEW_E = """            // PATCH-40: SAIR apaga TUDO, sem deixar vestigio.
            // Primeiro apaga as chaves locais (para nenhuma aba
            // restaurar o login do cache) e para TODOS os sinais
            // de vida (os dois intervalos sem id nao podiam ser
            // parados antes e recriavam a sessao depois do SAIR).
            // So depois apaga a sessao no Firestore.
            var uid = window.currentUserId || (firebase.auth().currentUser && firebase.auth().currentUser.uid);
            var _uidAuth = (firebase.auth().currentUser && firebase.auth().currentUser.uid) || null;
            try {
                localStorage.removeItem('quoridor_current_user_name');
                localStorage.removeItem('quoridor_current_user_id');
                localStorage.removeItem('quoridor_session_user');
                localStorage.removeItem('quoridor_session_id');
            } catch (eChave40) {}
            try { if (typeof sessionUpdateInterval !== 'undefined' && sessionUpdateInterval) clearInterval(sessionUpdateInterval); } catch (eIS) {}
            try { if (window._hbLoadInterval) clearInterval(window._hbLoadInterval); } catch (eHb40) {}
            try { if (window._sessaoIntervalV2) clearInterval(window._sessaoIntervalV2); } catch (eV240) {}
            currentUser = null;
            window.currentUserId = null;"""

# ---------- F. Vigia para os outros dois sinais tambem ----------
OLD_F = "try { if (typeof sessionUpdateInterval !== 'undefined' && sessionUpdateInterval) clearInterval(sessionUpdateInterval); } catch (eIV) {}"

NEW_F = """try { if (typeof sessionUpdateInterval !== 'undefined' && sessionUpdateInterval) clearInterval(sessionUpdateInterval); } catch (eIV) {}
                            // PATCH-40: para os outros dois sinais tambem.
                            try { if (window._hbLoadInterval) clearInterval(window._hbLoadInterval); } catch (eHb40b) {}
                            try { if (window._sessaoIntervalV2) clearInterval(window._sessaoIntervalV2); } catch (eV240b) {}"""

POINTS = [
    ("A. restaurarPerfil so com sessao no servidor", OLD_A, NEW_A, 1),
    ("B. updateSessionAlive exige Auth", OLD_B, NEW_B, 1),
    ("C. Sinal do load guarda o id", OLD_C, NEW_C, 1),
    ("D. Sinal do V2 guarda o id", OLD_D, NEW_D, 1),
    ("E. SAIR apaga chaves e para os 3 sinais", OLD_E, NEW_E, 1),
    ("F. Vigia para os outros dois sinais", OLD_F, NEW_F, 1),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-40-login-so-firestore.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, _new, expected in POINTS:
        c = text.count(old)
        print(f"{name}: encontrado {c}x (esperado: {expected}x)")
        if c != expected:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Dica: este patch precisa do patch-39 aplicado.")
            return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    for name, old, new, _expected in POINTS:
        text = text.replace(old, new)
        print(f"Aplicado: {name}")

    target.write_text(text, encoding="utf-8")
    print("Patch-40 aplicado.")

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
    print("1. Entra na conta, aperta SAIR, abre o Firestore")
    print("   e ve sessions: o documento some na hora.")
    print("2. Entra em OUTRA aba na hora: tem que entrar")
    print("   direto, sem dizer que ja esta online.")
    print("3. Recarrega a pagina na MESMA aba (F5): continua")
    print("   logado (a sessao e confirmada no servidor).")
    print("4. Fecha a aba sem SAIR e abre outra: depois de")
    print("   uns 60s entra direto (a sessao expirou).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
