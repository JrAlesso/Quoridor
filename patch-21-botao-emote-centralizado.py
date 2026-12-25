#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 21 — Botao EMOTE so com o nome e centralizado
Quoridor Online — script.js

Requer: patch-01 a patch-20 ja aplicados, nesta ordem.

AJUSTES PEDIDOS PELO ALESSANDRO:
  1. O botao era "EMOTE 😀". Agora e so "EMOTE", igual ao
     botao DESISTIR, que e so o nome.
  2. O botao estava um pouco para a esquerda. Causa: o botao
     tinha sido criado direto dentro do #menu-dropdown, fora
     de uma .row. O CSS do menu centraliza so o que esta
     dentro de .row (.row { display:flex; justify-content:center }
     e .btn-item { flex:1 }), que e como o DESISTIR esta no
     HTML. Fora da .row, o botao ficava com a largura do texto
     e encostado na esquerda. Agora o EMOTE e criado dentro
     de uma .row propria, igual a do DESISTIR, e ocupa a mesma
     largura, centralizado.

CORRECAO (3 pontos):
  A. criarBotaoEmote(): cria uma div .row (id emote-row) e
     coloca o botao dentro dela; texto passa a 'EMOTE' (1x).
  B. criarBotaoEmote(): anexa a .row ao menu, em vez do
     botao solto (1x).
  C. updateUndoButtonVisibility(): mostra/esconde a .row
     inteira no Online, em vez do botao sozinho (1x).

USO (no Termux, na pasta do jogo, depois do patch-20):
  python3 patch-21-botao-emote-centralizado.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD_A = """      var btn = document.createElement('button');
      btn.id = 'btnEmote';
      btn.className = 'btn-item';
      btn.textContent = 'EMOTE 😀';
      btn.style.display = 'none';"""

NEW_A = """      var row = document.createElement('div');
      row.className = 'row';
      row.id = 'emote-row';
      row.style.display = 'none';
      var btn = document.createElement('button');
      btn.id = 'btnEmote';
      btn.className = 'btn-item';
      btn.textContent = 'EMOTE';
      row.appendChild(btn);"""

OLD_B = "      dd.appendChild(btn);"
NEW_B = "      dd.appendChild(row);"

OLD_C = """      criarBotaoEmote();
      var _btnEmote = document.getElementById('btnEmote');
      if (_btnEmote) _btnEmote.style.display = _online ? 'block' : 'none';"""
NEW_C = """      criarBotaoEmote();
      var _rowEmote = document.getElementById('emote-row');
      if (_rowEmote) _rowEmote.style.display = _online ? 'flex' : 'none';"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-21-botao-emote-centralizado.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. botao EMOTE na .row, so o nome: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        print("Confira se o patch-20 ja foi aplicado.")
        return 2

    c_b = text.count(OLD_B)
    print(f"B. anexar a .row ao menu: encontrado {c_b}x (esperado: 1x)")
    if c_b != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    c_c = text.count(OLD_C)
    print(f"C. mostrar/esconder a .row: encontrado {c_c}x (esperado: 1x)")
    if c_c != 1:
        print("ABORTADO em 'C'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. botao EMOTE so com o nome, dentro da .row")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. .row anexada ao menu")
    text = text.replace(OLD_C, NEW_C, 1)
    print("Aplicado: C. menu mostra/esconde a .row inteira")

    target.write_text(text, encoding="utf-8")
    print("Patch-21 aplicado.")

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

    print("Pronto. Teste: no Online, abre o menu. O botao EMOTE")
    print("tem que estar escrito so EMOTE, com a mesma largura")
    print("e centralizado igual ao DESISTIR.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
