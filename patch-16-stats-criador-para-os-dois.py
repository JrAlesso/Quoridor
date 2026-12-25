#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 16 — Estatisticas do criador aparecem para os dois
Quoridor Online — script.js

Requer: patch-01 a patch-15 ja aplicados, nesta ordem.
Requer tambem: firestore.rules corrigido (users com allow read
para qualquer jogador logado) ja publicado, senao a leitura
do oponente continua negada.

SINTOMA:
  O card de estatisticas do oponente aparece, mas o do
  criador da sala nao aparece para ninguem: nem o criador
  vendo o proprio, nem o oponente vendo o do criador.
  Testado com outra conta: e o dado do criador que falta,
  nao a conta.

CAUSA (confirmada no codigo):
  O card do oponente le `usernames/{nome}` e depois
  `users/{uid}` no Firestore. Contas criadas por caminhos
  antigos guardavam as estatisticas so no celular
  (localStorage) e nunca criavam o documento `users/{uid}`
  no Firestore. Sem esse documento, nao ha nada para o
  oponente ler: o card ficava no "Carregando..." para
  sempre. A conta de teste (manu), criada depois, tinha
  os dois documentos, por isso o card dela aparecia.
  Alem disso, o proprio card so era reconhecido pelo
  G.meuIndice — se ele estivesse errado, clicar no proprio
  peao caia no caminho do oponente, que tambem falhava.

CORRECAO (3 pontos):
  A. iniciarJogoOnline(): ao entrar na partida, cada jogador
     sincroniza o proprio perfil no Firestore: cria/atualiza
     `users/{uid}` com as estatisticas locais atuais e
     `usernames/{nome}` com o uid. Assim, mesmo uma conta
     antiga sem documento passa a ter um, e o oponente
     consegue ler o card. Vale para criador e para quem entra.
  B. openInspect(): clicar no proprio peao e reconhecido
     tambem por `name === currentUser`, nao so por
     G.meuIndice. O proprio card passa a usar as estatisticas
     locais mesmo que o indice esteja errado.
  C. openInspect(): se o documento `users` do oponente nao
     existir, mostra "Dados não encontrados" em vez de ficar
     no "Carregando..." para sempre.

  Nao muda: regras, placar, skins, salas, nem o modo local.

USO (no Termux, na pasta do jogo, depois do patch-15):
  python3 patch-16-stats-criador-para-os-dois.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

PATCHES = [
    (
        "A. iniciarJogoOnline sincroniza meu perfil no Firestore",
        "    function iniciarJogoOnline(salald, nomeJogador, data) {\n      isOnlineMode = true;",
        "    function iniciarJogoOnline(salald, nomeJogador, data) {\n      isOnlineMode = true;\n      // SINCRONIZA MEU PERFIL: garante que meu documento users/{uid}\n      // e usernames/{nome} existam no Firestore com minhas estatisticas\n      // atuais, para o oponente conseguir ler meu card. Contas antigas,\n      // criadas so com dados locais, nao tinham esse documento — por\n      // isso o card do criador nao aparecia para ninguem.\n      try {\n        var _auSync = (typeof firebase !== 'undefined' && firebase.auth) ? firebase.auth().currentUser : null;\n        if (_auSync && currentUser) {\n          var _statsSync = (typeof getStats === 'function') ? getStats() : null;\n          if (_statsSync) {\n            db.collection('users').doc(_auSync.uid).set({ username: currentUser, normalizedUsername: currentUser.toLowerCase(), stats: _statsSync, updatedAt: firebase.firestore.FieldValue.serverTimestamp() }, { merge: true }).catch(function(){});\n            db.collection('usernames').doc(currentUser.toLowerCase()).set({ username: currentUser, uid: _auSync.uid, userId: _auSync.uid }, { merge: true }).catch(function(){});\n          }\n        }\n      } catch (e) {}",
    ),
    (
        "B. proprio card reconhecido tambem pelo nome",
        "        var _clicouEmMim = (playerIndex === G.meuIndice);",
        "        var _clicouEmMim = (playerIndex === G.meuIndice || name === currentUser);",
    ),
    (
        "C. documento ausente mostra mensagem em vez de travar",
        "            if (!userDoc || !userDoc.exists) return;",
        "            if (!userDoc || !userDoc.exists) { _renderAsync([{ label: 'Nome', value: name }, { label: 'Status', value: '❌ Dados não encontrados' }]); return; }",
    ),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-16-stats-criador-para-os-dois.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01 a patch-15 ja foram aplicados, nesta ordem.")
            return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    for name, old, new in PATCHES:
        text = text.replace(old, new, 1)
        print(f"Aplicado: {name}")

    target.write_text(text, encoding="utf-8")
    print("Patch-16 aplicado.")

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

    print("Pronto. Teste: crie uma sala NOVA, entre na partida,")
    print("espere uns segundos, e clique nos dois peoes, nos dois")
    print("celulares. Os dois tem que ver as estatisticas do")
    print("criador e do oponente.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
