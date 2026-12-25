#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 35 — tentativa barrada nao renova a sessao
Quoridor Online — script.js

Requer: patch-01 a patch-34 ja aplicados.

REGRA DO ALESSANDRO:
  Fechar a aba/navegador sem SAIR tem que liberar a
  entrada depois de um tempo curto (patch-34: 60 s).
  E o jogo e competitivo: uma conta, um login so.

O QUE FOI DESCOBERTO (teste ao vivo 09/12/2026):
  Depois do patch-34 no ar, a conta testemuse continuou
  barrada ("ja esta online") mesmo esperando 70 s,
  varias vezes, em dois ambientes diferentes. Esperar
  nao adiantava. A causa esta na ordem dos wrappers
  de login:

  O login passa por 4 wrappers, um dentro do outro.
  Os 3 de dentro (4368, 5499 e 5581) so olham o
  deviceId — e duas abas do mesmo navegador tem o
  MESMO deviceId — entao eles deixam passar e GRAVAM
  a sessao (lastSeen = agora) ANTES da checagem final.
  So o wrapper de fora (SESSAO_UNICA_V2) olha o tabId
  e barra a outra aba. Ou seja: cada tentativa barrada
  RENOVAVA a sessao sozinha, e o bloqueio nunca
  expirava. Esperar 60 s, 70 s ou 60 min nao adianta
  se a proxima tentativa renova tudo de novo.

CORRECAO:
  A. Wrapper 4368: nao grava mais a sessao no login.
     So checa e bloqueia; a gravacao fica para o
     wrapper de fora. (1x)
  B. Wrapper 5499: nao grava mais a sessao no login.
     So checa e bloqueia. (1x)
  C. Wrapper 5581: nao grava mais a sessao no login.
     Continua apagando sessao invalida (lastSeen=0,
     sem deviceId, futura), mas nao grava a nova —
     quem grava e o wrapper de fora. (1x)
  D. Wrapper SESSAO_UNICA_V2: continua sendo o UNICO
     que grava a sessao no login (com deviceId, tabId
     e lastSeen), depois de TODAS as checagens
     passarem. E so liga o sinal de vida (heartbeat)
     depois dessa gravacao. (1x)

  Depois disso, as checagens passam a ver o lastSeen
  ORIGINAL, nao um renovado na hora: sessao expirada
  (mais de 60 s sem sinal) pode ser assumida pela
  outra aba/aparelho, e tentativa barrada nao renova
  mais nada — o bloqueio expira sozinho.

  O que NAO muda: login unico continua (uma conta, um
  login); o vigia continua; o SAIR continua imediato
  (0 s); o timeout continua 60 s e o heartbeat 10 s
  (patch-34); criar conta nao muda.

USO (no Termux, na pasta do jogo, depois do patch-34):
  python3 patch-35-tentativa-nao-renova.py script.js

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

# ---------- A. Wrapper 4368: nao grava a sessao no login ----------
OLD_A = """                await sessionRef.set({ deviceId: deviceId, lastSeen: Date.now() }, { merge: true });
                window.currentUserId = uid;
                startSessionAlive();"""

NEW_A = """                // PATCH-35: nao grava a sessao aqui. Os wrappers
                // de dentro gravavam lastSeen ANTES da checagem
                // final (tabId) do wrapper de fora — cada tentativa
                // barrada renovava a sessao e o bloqueio nunca
                // expirava. So o wrapper de fora (SESSAO_UNICA_V2)
                // grava, depois de todas as checagens passarem.
                window.currentUserId = uid;"""

# ---------- B. Wrapper 5499: nao grava a sessao no login ----------
OLD_B = """                if (recent && data.deviceId !== deviceIdAtual) {
                    window.lastAuthError = 'Esta conta já está online em outro dispositivo.';
                    try { await firebase.auth().signOut(); } catch (e) {}
                    currentUser = null;
                    window.currentUserId = null;
                    var el = document.getElementById('login-error');
                    if (el) el.textContent = window.lastAuthError;
                    return false;
                }
            }
            await sessionRef.set({ deviceId: deviceIdAtual, lastSeen: Date.now() }, { merge: true });
            window.currentUserId = uid;
            return true;"""

NEW_B = """                if (recent && data.deviceId !== deviceIdAtual) {
                    window.lastAuthError = 'Esta conta já está online em outro dispositivo.';
                    try { await firebase.auth().signOut(); } catch (e) {}
                    currentUser = null;
                    window.currentUserId = null;
                    var el = document.getElementById('login-error');
                    if (el) el.textContent = window.lastAuthError;
                    return false;
                }
            }
            // PATCH-35: nao grava a sessao aqui (ver ponto A).
            window.currentUserId = uid;
            return true;"""

# ---------- C. Wrapper 5581: nao grava a sessao no login ----------
OLD_C = """            // Cria/atualiza sessão válida
            await sessionRef.set({ deviceId: deviceIdAtual, lastSeen: Date.now() }, { merge: true });
            window.currentUserId = uid;
            return true;"""

NEW_C = """            // PATCH-35: nao grava a sessao aqui (ver ponto A).
            // Quem grava e o wrapper de fora (SESSAO_UNICA_V2),
            // depois de todas as checagens passarem.
            window.currentUserId = uid;
            return true;"""

# ---------- D. SESSAO_UNICA_V2: unico que grava + liga o heartbeat ----------
OLD_D = """            // Atualiza sessão com este dispositivo e esta aba
            await sessionRef.set({ deviceId: deviceIdAtual, tabId: tabIdAtual, lastSeen: Date.now() }, { merge: true });"""

NEW_D = """            // Atualiza sessão com este dispositivo e esta aba
            // PATCH-35: este e o UNICO lugar que grava a sessao
            // no login, depois de todas as checagens passarem.
            await sessionRef.set({ deviceId: deviceIdAtual, tabId: tabIdAtual, lastSeen: Date.now() }, { merge: true });
            // So liga o sinal de vida depois que o login passou
            // em todas as checagens (antes era ligado no wrapper
            // de dentro e podia renovar a sessao antes da
            // checagem final).
            try { if (typeof startSessionAlive === 'function') startSessionAlive(); } catch (eHb35) {}"""

POINTS = [
    ("A. Wrapper 4368 nao grava sessao", OLD_A, NEW_A),
    ("B. Wrapper 5499 nao grava sessao", OLD_B, NEW_B),
    ("C. Wrapper 5581 nao grava sessao", OLD_C, NEW_C),
    ("D. V2 grava sozinho + liga heartbeat", OLD_D, NEW_D),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-35-tentativa-nao-renova.py [caminho/script.js]")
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
    print("Patch-35 aplicado.")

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

    print("Pronto. ANTES de testar, libere a testemuse:")
    print("apague o documento dela em sessions no Firebase")
    print("Console (sessoes antigas travadas nao saem sozinhas")
    print("enquanto alguem fica tentando entrar). Depois do")
    print("deploy, teste no site:")
    print("1. Entra na aba 1. Fecha a aba 1 sem SAIR.")
    print("2. Espera 70s e entra na aba 2: tem que entrar.")
    print("3. Com a aba 1 aberta, a aba 2 continua barrada.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
