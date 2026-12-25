#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 26 — Sair libera o login noutro dispositivo na hora
Quoridor Online — script.js

Requer: patch-01 a patch-25 ja aplicados, nesta ordem.

BUG REPORTADO PELO ALESSANDRO:
  E certo que nao pode dois logins na mesma conta. Quando
  tenta entrar e a conta esta logada, diz que esta logada
  (certo). Mas depois de SAIR e tentar entrar noutro
  dispositivo, continua dizendo que esta logado. Ele quer
  que, assim que sair, o login noutros dispositivos seja
  liberado imediatamente.

CAUSA (confirmada no codigo):
  O botao SAIR (btn-logout) chama o logoutUser() de dentro
  do DOMContentLoaded, que so faz signOut, limpa os dados
  locais e volta para a tela de login — ele NUNCA apaga o
  documento `sessions/{uid}` no Firestore. Os 3 wrappers
  que apagam a sessao ao sair existem no arquivo, mas eles
  envolvem o logoutUser() GLOBAL, que nenhum botao chama —
  ou seja, estavam mortos para o botao SAIR. Sem o apagar,
  a sessao so sumia quando o `beforeunload`/`pagehide`
  (nao confiavel no celular) conseguia apagar, ou 90s
  depois do ultimo heartbeat (SESSION_TIMEOUT). Por isso,
  logo depois de sair, o outro dispositivo ainda via a
  sessao como ativa e era bloqueado.
  Detalhe: um dos heartbeats de 30s so olha
  window.currentUserId + auth (nao olha currentUser), entao
  ele poderia recriar a sessao entre o apagar e o sair se
  nao fosse travado antes.

CORRECAO (1 ponto):
  A. logoutUser() de dentro do DOMContentLoaded: antes de
     deslogar, (1) salva o uid, (2) trava os heartbeats
     zerando currentUser/currentUserId e limpando o
     intervalo da sessao, (3) apaga `sessions/{uid}` com
     await, (4) ai sim faz signOut. Tem que ser antes do
     signOut: as regras do Firestore so deixam o dono
     apagar a propria sessao enquanto autenticado (1x).

USO (no Termux, na pasta do jogo, depois do patch-25):
  python3 patch-26-sair-libera-login.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se o trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD_A = """    async function logoutUser() {
      try {
        if (firebase.auth().currentUser) {
          await firebase.auth().signOut();
        }"""
NEW_A = """    async function logoutUser() {
      // SAIR LIBERA NA HORA: apaga a sessao no Firestore antes de
      // deslogar, para outro dispositivo poder entrar imediatamente.
      // Tem que ser antes do signOut: as regras so deixam o dono
      // apagar a propria sessao enquanto autenticado. Primeiro
      // trava os heartbeats, senao um deles recria a sessao entre
      // o apagar e o sair.
      var _uidSair = window.currentUserId || (firebase.auth().currentUser && firebase.auth().currentUser.uid);
      currentUser = null;
      window.currentUserId = null;
      try { if (typeof sessionUpdateInterval !== 'undefined' && sessionUpdateInterval) clearInterval(sessionUpdateInterval); } catch (eInt) {}
      try {
        if (_uidSair) await db.collection('sessions').doc(_uidSair).delete();
      } catch (eSair) {}
      try {
        if (firebase.auth().currentUser) {
          await firebase.auth().signOut();
        }"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-26-sair-libera-login.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. logout apaga a sessao antes de sair: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. sair apaga a sessao e libera o login na hora")

    target.write_text(text, encoding="utf-8")
    print("Patch-26 aplicado.")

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

    print("Pronto. Teste: entra com a conta no celular A, aperta")
    print("SAIR, e na mesma hora tenta entrar no celular B. Tem")
    print("que entrar direto, sem dizer que esta logado.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
