#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 18 — Conta orfa: Authentication existe, perfil sumiu
Quoridor Online — script.js

Requer: patch-01 a patch-16 ja aplicados (o patch-17 e independente
e pode ser aplicado antes ou depois).

SINTOMA (confirmado no codigo):
  Apagar tudo no Firestore NAO apaga o Firebase Authentication.
  Sao dois lugares separados. A conta "manu3", por exemplo, continua
  existindo no Authentication como
  u6d616e7533@quoridor-online-2823d.firebaseapp.com, mesmo com o
  Firestore vazio. Ai o jogo trava num loop sem saida:
    CRIAR -> usernames/manu3 nao existe, passa; mas
             createUserWithEmailAndPassword da
             auth/email-already-in-use -> "Conta ja existe. Faca login."
    ENTRAR -> signIn funciona, mas users/{uid} nao existe e o
             login desiste: "Perfil nao encontrado. Crie uma conta."
  Nem criar nem entrar funcionam. E como o Firestore foi apagado
  por inteiro, TODAS as contas ficam nesse estado, nao so a manu3.

CORRECAO (3 pontos, auto-reparo):
  A1. loginUser limpo (o que vale): se o signIn der certo mas o
      perfil users/{uid} nao existir, RECRIA o perfil
      (users/{uid} + usernames/{nome}) e deixa entrar, em vez
      de deslogar e recusar. Tenta reaproveitar as stats salvas
      no celular (localStorage); se nao houver, comeca do zero.
  A2. loginUser antigo (com tentativas de e-mail): mesmo reparo
      no bloco "LOGIN NUNCA cria users/{uid}".
  B.  createUser (2x, as duas definicoes): se der
      auth/email-already-in-use, tenta entrar com a senha
      digitada; se a senha estiver certa, recria o perfil e
      entra. Se a senha estiver errada, mantem a mensagem
      "Conta ja existe. Faca login."

  Nada muda para contas normais: criar e entrar continuam
  iguais quando o perfil existe. O patch so abre a saida do
  loop da conta orfa.

  Atencao: stats/ELO/skins que so existiam no Firestore foram
  perdidos quando o Firestore foi apagado. O reparo restaura
  o que estiver salvo no celular; o resto recomeca do zero.

USO (no Termux, na pasta do jogo):
  python3 patch-18-conta-orfa-repara-perfil.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---- A1. loginUser limpo: perfil ausente -> recria, nao recusa ----
OLD_A1 = """        var doc = await db.collection('users').doc(user.uid).get();
        if (!doc.exists) {
            await firebase.auth().signOut();
            window.lastAuthError = 'Perfil não encontrado. Crie uma conta.';
            return false;
        }

        var data = doc.data() || {};
        var displayName = data.username || username;
        var stats = data.stats || defaultUserStats();"""

NEW_A1 = """        var doc = await db.collection('users').doc(user.uid).get();
        var data, displayName, stats;
        if (!doc.exists) {
            // CONTA ORFA: existe no Authentication, mas o perfil sumiu
            // do Firestore (ex.: Firestore apagado). Recria o perfil
            // e deixa entrar, em vez de travar o login.
            try {
                stats = defaultUserStats();
                try { var _accA1 = getAccounts(); if (_accA1 && _accA1[username] && _accA1[username].stats) stats = _accA1[username].stats; } catch (eA1) {}
                await db.collection('users').doc(user.uid).set({
                    uid: user.uid,
                    username: username,
                    normalizedUsername: username.toLowerCase(),
                    emailAuth: email,
                    stats: stats,
                    createdAt: firebase.firestore.FieldValue.serverTimestamp()
                });
                await db.collection('usernames').doc(username.toLowerCase()).set({
                    uid: user.uid,
                    username: username,
                    emailAuth: email,
                    createdAt: firebase.firestore.FieldValue.serverTimestamp()
                });
                data = { username: username, stats: stats };
                displayName = username;
            } catch (eRepA1) {
                console.error('Nao foi possivel recriar o perfil:', eRepA1);
                await firebase.auth().signOut();
                window.lastAuthError = 'Perfil não encontrado. Crie uma conta.';
                return false;
            }
        } else {
            data = doc.data() || {};
            displayName = data.username || username;
            stats = data.stats || defaultUserStats();
        }"""

# ---- A2. loginUser antigo: mesmo reparo ----
OLD_A2 = """          var doc = await db.collection('users').doc(user.uid).get();

          // LOGIN NUNCA cria users/{uid}. Se nao existe, a conta esta incompleta.
          if (!doc.exists) {
            try { await firebase.auth().signOut(); } catch (e) {}
            window.lastAuthError = 'A conta existe no Authentication, mas o perfil do jogador nao foi encontrado.';
            return false;
          }

          var data = doc.data() || {};
          var displayName = data.username || username;
          var stats = data.stats || defaultUserStats();"""

NEW_A2 = """          var doc = await db.collection('users').doc(user.uid).get();

          var data, displayName, stats;
          if (!doc.exists) {
            // CONTA ORFA: existe no Authentication, mas o perfil sumiu
            // do Firestore (ex.: Firestore apagado). Recria o perfil
            // e deixa entrar, em vez de travar o login.
            try {
              stats = defaultUserStats();
              try { var _accA2 = getAccounts(); if (_accA2 && _accA2[username] && _accA2[username].stats) stats = _accA2[username].stats; } catch (eA2) {}
              await db.collection('users').doc(user.uid).set({
                uid: user.uid,
                username: username,
                normalizedUsername: normalizedUsername,
                emailAuth: candidates[c],
                stats: stats,
                createdAt: firebase.firestore.FieldValue.serverTimestamp()
              });
              await db.collection('usernames').doc(normalizedUsername).set({
                uid: user.uid,
                username: username,
                emailAuth: candidates[c],
                createdAt: firebase.firestore.FieldValue.serverTimestamp()
              });
              data = { username: username, normalizedUsername: normalizedUsername, stats: stats };
              displayName = username;
            } catch (eRepA2) {
              try { await firebase.auth().signOut(); } catch (e) {}
              window.lastAuthError = 'A conta existe no Authentication, mas o perfil do jogador nao foi encontrado.';
              return false;
            }
          } else {
            data = doc.data() || {};
            displayName = data.username || username;
            stats = data.stats || defaultUserStats();
          }"""

# ---- B. createUser: email ja em uso -> entra com a senha e recria ----
OLD_B = "        if (error.code === 'auth/email-already-in-use') window.lastAuthError = 'Conta já existe. Faça login.';"

NEW_B = """        if (error.code === 'auth/email-already-in-use') {
            // CONTA ORFA: o e-mail ja existe no Authentication, mas o
            // perfil sumiu do Firestore. Tenta entrar com a senha
            // digitada e recria o perfil.
            try {
                var _credB = await firebase.auth().signInWithEmailAndPassword(email, password);
                var _uidB = _credB.user && _credB.user.uid;
                if (!_uidB) throw new Error('sem uid');
                var _statsB = defaultUserStats();
                try { var _accB = getAccounts(); if (_accB && _accB[username] && _accB[username].stats) _statsB = _accB[username].stats; } catch (eB) {}
                await db.collection('users').doc(_uidB).set({
                    uid: _uidB,
                    username: username,
                    normalizedUsername: normalizedUsername,
                    emailAuth: email,
                    stats: _statsB,
                    createdAt: firebase.firestore.FieldValue.serverTimestamp()
                });
                await db.collection('usernames').doc(normalizedUsername).set({
                    uid: _uidB,
                    username: username,
                    emailAuth: email,
                    createdAt: firebase.firestore.FieldValue.serverTimestamp()
                });
                var _accountsB = getAccounts();
                _accountsB[username] = { uid: _uidB, userId: _uidB, username: username, normalizedUsername: normalizedUsername, stats: _statsB };
                saveAccounts(_accountsB);
                currentUser = username;
                window.currentUserId = _uidB;
                return true;
            } catch (eHealB) {
                window.lastAuthError = 'Conta já existe. Faça login.';
            }
        }"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-18-conta-orfa-repara-perfil.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a1 = text.count(OLD_A1)
    print(f"A1. login limpo, perfil ausente: encontrado {c_a1}x (esperado: 1x)")
    if c_a1 != 1:
        print("ABORTADO em 'A1'. Nada foi alterado.")
        return 2

    c_a2 = text.count(OLD_A2)
    print(f"A2. login antigo, perfil ausente: encontrado {c_a2}x (esperado: 1x)")
    if c_a2 != 1:
        print("ABORTADO em 'A2'. Nada foi alterado.")
        return 2

    c_b = text.count(OLD_B)
    print(f"B. create, email ja em uso: encontrado {c_b}x (esperado: 2x)")
    if c_b != 2:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A1, NEW_A1, 1)
    print("Aplicado: A1. login limpo recria o perfil orfao")
    text = text.replace(OLD_A2, NEW_A2, 1)
    print("Aplicado: A2. login antigo recria o perfil orfao")
    text = text.replace(OLD_B, NEW_B)
    print("Aplicado: B. criar com email em uso entra e recria o perfil (2x)")

    target.write_text(text, encoding="utf-8")
    print("Patch-18 aplicado.")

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

    print("Pronto. Teste: ENTRAR com a manu3 e a senha dela.")
    print("Tem que entrar e o perfil ser recriado. Depois CRIAR")
    print("uma conta nova tambem tem que funcionar.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
