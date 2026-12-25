#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 32 — SAIR confirma que a sessao sumiu (logout imediato de verdade)
Quoridor Online — script.js

Requer: patch-01 a patch-31 ja aplicados.

BUG CONFIRMADO EM TESTE NO SITE (08/12/2026, conta de teste):
  Entrar, SAIR e entrar de novo NA MESMA aba funciona.
  Segunda aba barrada enquanto a primeira esta logada: certo.
  Mas apertar SAIR na primeira aba e tentar entrar na
  segunda CONTINUA barrado com "ja esta online em outro
  dispositivo" — recarregar a segunda aba nao resolveu,
  esperar 60s nao resolveu, o bloqueio durou 3 a 4 min.
  So depois de um NOVO ciclo (entrar de novo na aba 1
  e SAIR de novo) a aba 2 entrou na hora.
  Conclusao: o primeiro delete da sessao NAO pegou no
  servidor (o erro era engolido em silencio), e so o
  segundo delete funcionou.

CAUSA:
  O logout apagava a sessao com um `delete()` dentro de
  `try { ... } catch (e) {}` — se o delete falhasse ou
  demorasse (long-polling), ninguem ficava sabendo e a
  sessao continuava no Firestore, barrando o outro
  aparelho. Alem disso, o delete usava um unico uid
  (currentUserId ou auth.uid); se um deles estivesse
  divergente, o documento certo nao era apagado.

CORRECAO (1 ponto, no logout efetivo SESSAO_UNICA_V2):
  A. O logout passa a apagar a sessao para OS DOIS uids
     candidatos (currentUserId e auth.uid, sem repetir),
     CONFIRMAR lendo o documento depois (se continuar
     la, tenta de novo, ate 3x com 500ms entre elas) e
     REGISTRAR o erro no console (console.error) em vez
     de engolir — se depois de 3 tentativas a sessao
     continuar la, fica registrado. So depois da
     confirmacao ele desloga (signOut) e volta ao login.
     (1x)

  O que NAO muda: o login unico continua igual; o vigia
  continua; o bloqueio de 60 min continua; os sinais
  continuam escrevendo so o lastSeen. O SAIR pode levar
  1 ou 2 segundos a mais quando a conexao esta lenta,
  porque agora ele so volta ao login depois de confirmar
  que a sessao sumiu — e e isso que garante o imediato
  do outro lado.

USO (no Termux, na pasta do jogo, depois do patch-31):
  python3 patch-32-sair-confirma-sessao.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se o trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD = """            // Desliga o vigia antes de apagar, para nao se expulsar.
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
            return await originalLogoutUser.apply(this, arguments);"""

NEW = """            // Desliga o vigia antes de apagar, para nao se expulsar.
            try { if (window._sessaoUnsubscribe) { var _uSair = window._sessaoUnsubscribe; window._sessaoUnsubscribe = null; _uSair(); } } catch (eUS) {}
            // Trava os sinais de 30s antes do apagar, senao um
            // deles recria a sessao entre o apagar e o sair.
            var uid = window.currentUserId || (firebase.auth().currentUser && firebase.auth().currentUser.uid);
            var _uidAuth = (firebase.auth().currentUser && firebase.auth().currentUser.uid) || null;
            currentUser = null;
            window.currentUserId = null;
            try { if (typeof sessionUpdateInterval !== 'undefined' && sessionUpdateInterval) clearInterval(sessionUpdateInterval); } catch (eIS) {}
            // SAIR CONFIRMA QUE A SESSAO SUMIU: o delete e assincrono
            // e podia falhar/devagar em silencio, deixando a sessao
            // no Firestore e o outro aparelho barrado mesmo depois
            // do SAIR. Apaga para os dois uids candidatos (sem
            // repetir), confere lendo o documento e tenta de novo
            // ate 3x; se nao sumir, registra o erro no console.
            var _uidsSair = [];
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
            }
            return await originalLogoutUser.apply(this, arguments);"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-32-sair-confirma-sessao.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c = text.count(OLD)
    print(f"A. SAIR confirma que a sessao sumiu: encontrado {c}x (esperado: 1x)")
    if c != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD, NEW, 1)
    print("Aplicado: A. SAIR confirma que a sessao sumiu")

    target.write_text(text, encoding="utf-8")
    print("Patch-32 aplicado.")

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
    print("1. Aba 1 logada. Aba 2 tenta entrar na mesma")
    print("   conta: tem que ser barrada.")
    print("2. Aperta SAIR na aba 1 e entra na aba 2 na")
    print("   mesma hora: tem que entrar direto, de")
    print("   primeira, sem precisar entrar e sair de novo.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
