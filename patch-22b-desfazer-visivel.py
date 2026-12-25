#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 22b — Botao DESFAZER sempre visivel abaixo do MENU
Quoridor Online — script.js

Requer: patch-01 a patch-22 ja aplicados, nesta ordem.

PROBLEMA:
  O botao DESFAZER (3) do patch-22 era criado DEPOIS do
  #menu-container, no fim da coluna da tela. O body tem
  overflow:hidden e o conteudo do jogo ja ocupa quase a tela
  toda, entao o botao podia cair para fora da area visivel
  (abaixo da dobra) e o jogador nao o via.

CORRECAO (1 ponto):
  A. mostrarBotaoDesfazerParede(): o botao passa a ser criado
     DENTRO do #menu-container, logo abaixo do botao MENU, com
     o container em coluna (flex-direction:column) e itens
     centralizados. O menu dropdown e position:absolute, entao
     nao e afetado pela mudanca. O botao fica exatamente
     abaixo do MENU, no fluxo visivel da tela (1x).

USO (no Termux, na pasta do jogo, depois do patch-22):
  python3 patch-22b-desfazer-visivel.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se o trecho nao for encontrado na contagem esperada, aborta
  SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD_A = """        var mc = document.getElementById('menu-container');
        if (mc && mc.parentNode) mc.parentNode.insertBefore(btn, mc.nextSibling);
        else document.body.appendChild(btn);"""
NEW_A = """        var mc = document.getElementById('menu-container');
        if (mc) { mc.style.flexDirection = 'column'; mc.style.alignItems = 'center'; mc.appendChild(btn); }
        else document.body.appendChild(btn);"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-22b-desfazer-visivel.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. botao dentro do menu-container: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        print("Confira se o patch-22 ja foi aplicado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. botao DESFAZER dentro do menu, abaixo do MENU")

    target.write_text(text, encoding="utf-8")
    print("Patch-22b aplicado.")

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

    print("Pronto. Teste: coloca uma parede. O botao DESFAZER (3)")
    print("tem que aparecer colado abaixo do botao MENU.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
