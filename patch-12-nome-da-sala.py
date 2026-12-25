#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 12 — Nome da sala digitado aparece na lista
Quoridor Online — script.js

Requer: patch-01 a patch-11 ja aplicados, nesta ordem.

SINTOMA:
  O jogador digita um nome para a sala, mas ao criar ela
  aparece na lista com o nome do jogador, nao com o nome
  digitado.

CAUSA (confirmada no codigo):
  O botao "Criar Sala" lia o nome digitado, mas nao usava:
    var nomeSala = (...sala-nome-input...).trim() || currentUser;
    criarSala(currentUser, senhaSala);   // nomeSala descartado
  E criarSala() guardava so jogador1 = nomeJogador, sem
  nenhum campo de nome da sala. A lista, por sua vez,
  mostrava data.jogador1 como se fosse o nome da sala:
    var jogador = data.jogador1 || 'Anônimo';
  Entao a sala sempre aparecia com o nome do criador.

  Isso veio do patch-06, que corrigiu o ELO passando
  currentUser como jogador1 em vez do texto digitado.
  O patch-06 estava certo para o jogador, mas o nome da
  sala ficou perdido no caminho.

CORRECAO (4 pontos, sem mexer no placar):
  A. Botao "Criar Sala" passa o nome digitado como 3o
     argumento: criarSala(currentUser, senhaSala, nomeSala).
  B. criarSala() recebe o 3o parametro nomeSala.
  C. criarSala() guarda nomeSala no documento da sala,
     separado de jogador1.
  D. A lista mostra data.nomeSala se existir, senao cai
     para data.jogador1 (salas antigas, sem nome, continuam
     aparecendo com o nome do criador).

  O PLACAR NAO MUDA: jogador1 continua sendo currentUser,
  G.p1Name continua o nome do jogador, com as informacoes
  de jogo dele. So o nome exibido na LISTA de salas passa
  a ser o nome digitado.

USO (no Termux, na pasta do jogo, depois do patch-11):
  python3 patch-12-nome-da-sala.py script.js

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
        "A. botao Criar Sala passa o nome digitado",
        "        var nomeSala = (document.getElementById('sala-nome-input').value || '').trim() || currentUser;\n        var senhaSala = (document.getElementById('sala-senha-input').value || '').trim();\n        criarSala(currentUser, senhaSala);",
        "        var nomeSala = (document.getElementById('sala-nome-input').value || '').trim() || currentUser;\n        var senhaSala = (document.getElementById('sala-senha-input').value || '').trim();\n        criarSala(currentUser, senhaSala, nomeSala);",
    ),
    (
        "B. criarSala recebe o nome da sala",
        "    function criarSala(nomeJogador, senha) {",
        "    function criarSala(nomeJogador, senha, nomeSala) {",
    ),
    (
        "C. criarSala guarda nomeSala separado de jogador1",
        "      var dados = {\n        jogador1: nomeJogador,",
        "      var dados = {\n        jogador1: nomeJogador,\n        nomeSala: nomeSala || nomeJogador,",
    ),
    (
        "D. lista mostra o nome da sala, nao o jogador",
        "            var jogador = data.jogador1 || 'Anônimo';",
        "            var jogador = data.nomeSala || data.jogador1 || 'Anônimo'; // NOME DA SALA: mostra o nome digitado, nao o jogador",
    ),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-12-nome-da-sala.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01 a patch-11 ja foram aplicados, nesta ordem.")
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
    print("Patch-12 aplicado.")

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

    print("Pronto. Teste: crie uma sala NOVA com um nome, ex.")
    print("'Partida relampago'. Na lista tem que aparecer")
    print("'Partida relampago', nao o seu nome. No tabuleiro,")
    print("o placar continua com o seu nome de jogador.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
