#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 27 — Um login por conta: vigia expulsa na hora
Quoridor Online — script.js

Requer: patch-01 a patch-26 ja aplicados, nesta ordem.

BUG REPORTADO PELO ALESSANDRO (confirmado no site no ar):
  A ideia e apenas UM login por conta/dispositivo. Se outra
  pessoa tentar entrar, ela deve receber a mensagem de que
  ja esta logada e NAO pode entrar. Mas no site (deploy
  2026-12-06, patches 01-16) ele conseguiu fazer login na
  mesma conta em dois aparelhos ao mesmo tempo: login
  duplicado. Isso nao podia acontecer.

CAUSA (confirmada no codigo, com teste de execucao):
  O bloqueio de segundo login so olha o `lastSeen` da
  sessao: bloqueia apenas se o outro aparelho mandou sinal
  ha menos de 90 segundos. No celular, quando o jogo fica
  em segundo plano, o navegador reduz/pausa os sinais de
  30s — a sessao passa de 90s sem sinal, parece
  abandonada, e o segundo aparelho entra. Depois disso
  NADA expulsava o primeiro: o sinal dele voltava a
  escrever na sessao e os dois ficavam logados.
  Correcao honesta sobre o patch-26: ele alterou o
  logoutUser() antigo, que estava MORTO no arquivo (uma
  definicao posterior com o mesmo nome vale mais e e ela
  que o botao SAIR chama, ja com os wrappers que apagam
  a sessao). Ou seja, o patch-26 nao mudou nada no jogo.
  Este patch-27 corrige de verdade, no codigo que vale.

CORRECAO (2 pontos, no wrapper SESSAO_UNICA_V2, que e o
que realmente roda no login/logout):
  A. Login: depois de criar a sessao, liga um VIGIA
     (onSnapshot) no documento `sessions/{uid}`. Se o
     deviceId do documento mudar para outro aparelho, o
     aparelho antigo e DESLOGADO NA HORA: para os sinais,
     faz signOut, limpa os dados locais, mostra "Sua conta
     entrou em outro dispositivo. Voce foi desconectado."
     e volta para a tela de login. O vigia NAO apaga o
     documento da sessao, porque agora ele e do outro
     aparelho. (1x)
  B. Logout (SAIR): desliga o vigia antes de apagar a
     sessao (para nao se expulsar), trava os sinais de
     30s zerando currentUser/currentUserId antes do
     apagar (senao um sinal recria a sessao entre o
     apagar e o sair) e so entao apaga a sessao e
     desloga. Assim o SAIR continua liberando o login
     noutro aparelho na hora. (1x)

  O bloqueio continua como era: enquanto o aparelho
  estiver ativo (sinal fresco), o segundo login e
  barrado com "Esta conta ja esta online em outro
  dispositivo.". O vigia cobre o caso em que o segundo
  entrou pela janela de 90s: o primeiro e expulso
  assim que voltar, e nunca ficam dois logados.

USO (no Termux, na pasta do jogo, depois do patch-26):
  python3 patch-27-um-login-vigia-expulsa.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---- A. Login: liga o vigia da sessao depois de criar a sessao ----
OLD_A = """            // Atualiza sessão com este dispositivo
            await sessionRef.set({ deviceId: deviceIdAtual, lastSeen: Date.now() }, { merge: true });
            return true;
        };
    }

    // Wrapper createUser"""
NEW_A = """            // Atualiza sessão com este dispositivo
            await sessionRef.set({ deviceId: deviceIdAtual, lastSeen: Date.now() }, { merge: true });

            // VIGIA DA SESSAO: um login por conta. Se outro
            // aparelho assumir esta sessao (deviceId mudar),
            // este aparelho e deslogado NA HORA. Sem o vigia,
            // dois aparelhos ficavam logados quando o segundo
            // entrava pela janela de 90s sem sinal.
            try {
                if (window._sessaoUnsubscribe) { try { window._sessaoUnsubscribe(); } catch (eU) {} }
                window._sessaoUnsubscribe = sessionRef.onSnapshot(function (snapVigia) {
                    try {
                        if (!snapVigia || !snapVigia.exists) return;
                        var dVigia = snapVigia.data() || {};
                        if (dVigia.deviceId && dVigia.deviceId !== deviceIdAtual) {
                            // Outro aparelho assumiu: sai imediato,
                            // sem apagar o documento (agora e dele).
                            try { if (window._sessaoUnsubscribe) { var _uV = window._sessaoUnsubscribe; window._sessaoUnsubscribe = null; _uV(); } } catch (eU2) {}
                            try { if (typeof sessionUpdateInterval !== 'undefined' && sessionUpdateInterval) clearInterval(sessionUpdateInterval); } catch (eIV) {}
                            currentUser = null;
                            window.currentUserId = null;
                            try { firebase.auth().signOut().catch(function () {}); } catch (eSO) {}
                            try {
                                localStorage.removeItem('quoridor_current_user_id');
                                localStorage.removeItem('quoridor_current_user_name');
                                localStorage.removeItem('quoridor_session_user');
                                localStorage.removeItem('quoridor_session_id');
                            } catch (eLS) {}
                            window.lastAuthError = 'Sua conta entrou em outro dispositivo. Você foi desconectado.';
                            var elVigia = document.getElementById('login-error');
                            if (elVigia) elVigia.textContent = window.lastAuthError;
                            if (typeof setLoginUI === 'function') setLoginUI(true);
                            if (typeof showScreen === 'function') showScreen('login-screen');
                        }
                    } catch (eVigia) {}
                });
            } catch (eVigia2) {}
            return true;
        };
    }

    // Wrapper createUser"""

# ---- B. Logout: desliga o vigia e trava os sinais antes de apagar ----
OLD_B = """    // Wrapper logoutUser
    if (typeof logoutUser === 'function') {
        var originalLogoutUser = logoutUser;
        logoutUser = async function () {
            try {
                var uid = window.currentUserId || (firebase.auth().currentUser && firebase.auth().currentUser.uid);
                if (uid) await db.collection('sessions').doc(uid).delete();
            } catch (e) {}
            return await originalLogoutUser.apply(this, arguments);
        };
    }"""
NEW_B = """    // Wrapper logoutUser
    if (typeof logoutUser === 'function') {
        var originalLogoutUser = logoutUser;
        logoutUser = async function () {
            // Desliga o vigia antes de apagar, para nao se expulsar.
            try { if (window._sessaoUnsubscribe) { var _uSair = window._sessaoUnsubscribe; window._sessaoUnsubscribe = null; _uSair(); } } catch (eUS) {}
            // Trava os sinais de 30s antes do apagar, senao um
            // deles recria a sessao entre o apagar e o sair.
            var uid = window.currentUserId || (firebase.auth().currentUser && firebase.auth().currentUser.uid);
            currentUser = null;
            window.currentUserId = null;
            try { if (typeof sessionUpdateInterval !== 'undefined' && sessionUpdateInterval) clearInterval(sessionUpdateInterval); } catch (eIS) {}
            try {
                if (uid) await db.collection('sessions').doc(uid).delete();
            } catch (e) {}
            return await originalLogoutUser.apply(this, arguments);
        };
    }"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-27-um-login-vigia-expulsa.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. login liga o vigia da sessao: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    c_b = text.count(OLD_B)
    print(f"B. logout desliga o vigia e trava os sinais: encontrado {c_b}x (esperado: 1x)")
    if c_b != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. login liga o vigia da sessao")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. logout desliga o vigia e trava os sinais")

    target.write_text(text, encoding="utf-8")
    print("Patch-27 aplicado.")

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

    print("Pronto. Teste com 2 celulares:")
    print("1. Celular A logado. Celular B tenta entrar na mesma")
    print("   conta: tem que ser barrado com 'ja esta online'.")
    print("2. Deixa o A em segundo plano uns 2 min, entra com B,")
    print("   depois volta para o A: o A tem que ser deslogado")
    print("   na hora com 'entrou em outro dispositivo'.")
    print("3. Aperta SAIR no A e entra com o B na mesma hora:")
    print("   tem que entrar direto.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
