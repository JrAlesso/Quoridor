#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 25 — Conta excluida volta zerada, sem recuperar dados
Quoridor Online — script.js

Requer: patch-01 a patch-24 ja aplicados, nesta ordem.

BUG REPORTADO PELO ALESSANDRO:
  Ao excluir a conta/dados no Firestore e tentar entrar
  depois, o jogo diz que nao ha cadastro e manda para a aba
  de criar conta (certo). Mas ao criar com o mesmo nome e
  senha, os dados antigos sao RECUPERADOS, e nao zerados.
  Para conta excluida, os dados devem ser zerados: criar
  com o mesmo nome e senha deve criar a conta zerada, como
  se fosse a primeira vez no jogo, nao importa se a conta
  existiu um dia.

CAUSA (confirmada no codigo):
  O patch-18 (reparo da conta orfa) recriava o perfil
  tentando reaproveitar as estatisticas salvas no celular
  (localStorage, getAccounts()), antes de cair para o zero:
    stats = defaultUserStats();
    try { ... if (conta local tem stats) stats = stats locais; }
  Como o celular ainda guardava os dados antigos, o perfil
  recriado no Firestore voltava com ELO, partidas, titulos
  e tudo — nos 3 caminhos do reparo: entrar limpo (A1),
  entrar antigo (A2) e criar com e-mail ja em uso (B, 2x).
  O caminho de criar conta realmente nova ja usava
  defaultUserStats() e estava certo.

CORRECAO (3 pontos, 4 linhas):
  A. Login antigo (A2): tira o reaproveitamento das stats
     locais; perfil recriado sempre com defaultUserStats()
     (1x).
  B. Login limpo (A1): o mesmo (1x).
  C. Criar com e-mail ja em uso (B): o mesmo, nas duas
     definicoes de createUser (2x).

  O reparo continua funcionando: a conta orfa entra e o
  perfil e recriado — so que zerado. Contas normais nao
  mudam: entrar e criar continuam iguais quando o perfil
  existe no Firestore. O dado local do celular tambem e
  sobrescrito com o zero no login/criacao, entao nao volta
  a aparecer depois.

USO (no Termux, na pasta do jogo, depois do patch-24):
  python3 patch-25-conta-excluida-zerada.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---- A. Login antigo (A2): sem reaproveitar stats locais ----
OLD_A = "              try { var _accA2 = getAccounts(); if (_accA2 && _accA2[username] && _accA2[username].stats) stats = _accA2[username].stats; } catch (eA2) {}"
NEW_A = "              // CONTA EXCLUIDA: recria zerada, sem reaproveitar dados do celular."

# ---- B. Login limpo (A1): sem reaproveitar stats locais ----
OLD_B = "                try { var _accA1 = getAccounts(); if (_accA1 && _accA1[username] && _accA1[username].stats) stats = _accA1[username].stats; } catch (eA1) {}"
NEW_B = "                // CONTA EXCLUIDA: recria zerada, sem reaproveitar dados do celular."

# ---- C. Criar com e-mail ja em uso (B): sem reaproveitar stats locais (2x) ----
OLD_C = "                try { var _accB = getAccounts(); if (_accB && _accB[username] && _accB[username].stats) _statsB = _accB[username].stats; } catch (eB) {}"
NEW_C = "                // CONTA EXCLUIDA: recria zerada, sem reaproveitar dados do celular."

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-25-conta-excluida-zerada.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. login antigo sem reaproveitar: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    c_b = text.count(OLD_B)
    print(f"B. login limpo sem reaproveitar: encontrado {c_b}x (esperado: 1x)")
    if c_b != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    c_c = text.count(OLD_C)
    print(f"C. criar com e-mail em uso sem reaproveitar: encontrado {c_c}x (esperado: 2x)")
    if c_c != 2:
        print("ABORTADO em 'C'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. login antigo recria zerado")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. login limpo recria zerado")
    text = text.replace(OLD_C, NEW_C)
    print("Aplicado: C. criar com e-mail em uso recria zerado (2x)")

    target.write_text(text, encoding="utf-8")
    print("Patch-25 aplicado.")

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

    print("Pronto. Teste: exclui os dados no Firestore, tenta")
    print("entrar (vai para criar conta), cria com o mesmo nome")
    print("e senha. A conta tem que entrar ZERADA: 0 partidas,")
    print("ELO 0, nivel 1, sem titulos nem skins.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
