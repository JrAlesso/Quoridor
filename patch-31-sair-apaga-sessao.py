#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 31 — SAIR apaga a sessao na hora (logout imediato)
Quoridor Online — script.js

Requer: patch-01 a patch-30 ja aplicados.

BUG REPORTADO PELO ALESSANDRO:
  O login unico funciona (patch-30), mas o logout nao
  e imediato: depois de apertar SAIR, o outro aparelho
  / aba continua barrado, como se ainda estivesse logado.

CAUSA (confirmada com simulacao no script.js real):
  O botao SAIR (`btn-logout`) e ligado na linha 3909 com
  `addEventListener('click', logoutUser)`. Essa linha roda
  DURANTE o carregamento do script, ANTES dos wrappers
  de sessao (que vem depois, nas linhas 4426, 5548 e
  6220). O `addEventListener` captura a FUNCAO que o
  `logoutUser` era naquele momento — a versao LIMPA
  (linha 5910), que so faz signOut e limpa dados locais:
  ela NUNCA apaga `sessions/{uid}`. Os wrappers (que
  apagam a sessao, patch-26 e patch-27) reatribuem a
  variavel global `logoutUser` depois, mas o botao
  continua segurando a referencia ANTIGA. Resultado:
  clicar em SAIR desloga, mas a sessao fica no
  Firestore — e o outro aparelho fica barrado por ate
  60 minutos. Foi por isso que o logout nunca foi
  imediato, mesmo com os patches 26 e 27 certos.
  Simulacao: apos clicar no SAIR, a sessao CONTINUAVA
  existindo (apesar do auth ja estar null).

CORRECAO (1 ponto):
  A. O botao passa a chamar uma funcao que procura o
     `logoutUser` NA HORA DO CLIQUE, em vez de capturar
     a funcao na hora da ligacao. No clique, o global
     `logoutUser` ja e o wrapper SESSAO_UNICA_V2, que
     desliga o vigia, trava os sinais, APAGA a sessao
     e so entao desloga. (1x)

  O que NAO muda: o login unico continua igual; o
  vigia continua; o bloqueio de 60 min continua. So o
  SAIR passa a usar o logout com wrappers — o que os
  patches 26/27 ja tinham preparado e o botao nunca
  chamou.

USO (no Termux, na pasta do jogo, depois do patch-30):
  python3 patch-31-sair-apaga-sessao.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se o trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD = "    if (btnLogout) btnLogout.addEventListener('click', logoutUser);"
NEW = ("    // SAIR chama o logoutUser ATUAL (com wrappers): o botao e ligado\n"
       "    // antes dos wrappers, entao passar `logoutUser` direto capturava\n"
       "    // a versao limpa, que nao apaga a sessao. Esta funcao procura o\n"
       "    // logoutUser na hora do clique, quando ele ja e o wrapper que\n"
       "    // apaga sessions/{uid} e libera o login na hora.\n"
       "    if (btnLogout) btnLogout.addEventListener('click', function () { logoutUser(); });")

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-31-sair-apaga-sessao.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c = text.count(OLD)
    print(f"A. botao SAIR chama o logoutUser atual: encontrado {c}x (esperado: 1x)")
    if c != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD, NEW, 1)
    print("Aplicado: A. botao SAIR chama o logoutUser atual")

    target.write_text(text, encoding="utf-8")
    print("Patch-31 aplicado.")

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
    print("   mesma hora: tem que entrar direto.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
