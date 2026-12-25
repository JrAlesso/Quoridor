#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 29 — Volta o bloqueio para 60 minutos (como era)
Quoridor Online — script.js

Requer: patch-01 a patch-27 ja aplicados (o patch-28 pode
estar aplicado ou nao; este patch aceita os dois estados).

ANALISE PEDIDA PELO ALESSANDRO (regras + codigo antigo):
  REGRAS: conferidas. A regra de `sessions/{uid}` e a
  MESMA no arquivo original do GitHub e no corrigido do
  patch-16: `allow read, write: if request.auth != null
  && request.auth.uid == uid`. O dono pode ler e escrever
  a propria sessao. As regras NAO sao o problema — o
  bloqueio, a escrita da sessao e o vigia sao todos
  permitidos por elas.
  CODIGO ANTIGO: no arquivo recebido em 2026-12-06, o
  tempo da sessao era 60 MINUTOS em 6 lugares
  (`60 * 60 * 1000`). Com 60 minutos, o segundo login
  ficava barrado por 1 hora depois do ultimo sinal do
  primeiro aparelho — login duplicado praticamente nao
  acontecia, como o Alessandro lembrou. O patch-05 (meu,
  de 2026-12-06) baixou isso para 90 SEGUNDOS para
  resolver o travamento de quem nao conseguia entrar
  depois de fechar o app — e foi ISSO que abriu o buraco
  do login duplicado: bastava o primeiro aparelho ficar
  90s sem sinal (segundo plano no celular) e o segundo
  entrava. O patch-28 (10 min) ainda era 6x menor que
  o original. Erro meu; esta aqui a correcao.

CORRECAO (6 pontos: volta os 60 minutos originais):
  A. SESSION_TIMEOUT nas 3 definicoes (global x2 e
     SESSAO_UNICA_V2 x1). Aceita o valor atual em 90s
     (sem patch-28) ou em 10 min (com patch-28). (3x)
  B. Checagens de login FIX_SESSAO_SIMPLES e
     FIX_SESSAO_ANTIGAS (o "recente"). Aceita 90s ou
     10 min como valor atual. (2x)
  C. Limite de "sinal no futuro" (contra relogio
     adiantado) volta para 60 min, como era. (1x)

  O que NAO muda: o SAIR continua apagando a sessao e
  liberando o login na hora (patch-27); o vigia
  continua expulsando o aparelho antigo se o novo
  assumir (patch-27); os sinais continuam escrevendo
  so o lastSeen, sem roubar a sessao (patch-28).
  Troca honesta: se o aparelho for FECHADO sem apertar
  SAIR (queda, fechar o app), o segundo aparelho fica
  barrado por ate 60 min — era assim no original. Para
  liberar na hora nesses casos, e so apertar SAIR antes
  de fechar, ou apagar o documento em `sessions` no
  console do Firebase.

USO (no Termux, na pasta do jogo, depois do patch-27
— com ou sem o patch-28):
  python3 patch-29-bloqueio-60min-como-era.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# Cada ponto aceita o valor atual em 90s (sem patch-28) ou
# em 10 min (com patch-28). O destino e sempre 60 minutos.
SITES = [
    ("A1. SESSION_TIMEOUT global",
     ["var deviceId = null;\nvar SESSION_TIMEOUT = 90 * 1000; // 90 segundos",
      "var deviceId = null;\nvar SESSION_TIMEOUT = 10 * 60 * 1000; // 10 minutos"],
     "var deviceId = null;\nvar SESSION_TIMEOUT = 60 * 60 * 1000; // 60 minutos"),
    ("A2. SESSION_TIMEOUT global (2a)",
     ["var deviceId = getDeviceId();\nvar SESSION_TIMEOUT = 90 * 1000;",
      "var deviceId = getDeviceId();\nvar SESSION_TIMEOUT = 10 * 60 * 1000;"],
     "var deviceId = getDeviceId();\nvar SESSION_TIMEOUT = 60 * 60 * 1000;"),
    ("A3. SESSION_TIMEOUT SESSAO_UNICA_V2",
     ["    var SESSION_TIMEOUT = 90 * 1000; // 90 segundos",
      "    var SESSION_TIMEOUT = 10 * 60 * 1000; // 10 minutos"],
     "    var SESSION_TIMEOUT = 60 * 60 * 1000; // 60 minutos"),
    ("B1. checagem FIX_SESSAO_SIMPLES",
     ["                var recent = (Date.now() - lastSeen) < (90 * 1000);",
      "                var recent = (Date.now() - lastSeen) < (10 * 60 * 1000);"],
     "                var recent = (Date.now() - lastSeen) < (60 * 60 * 1000);"),
    ("B2. checagem FIX_SESSAO_ANTIGAS",
     ["                var recent = isValid && (now - lastSeen) < (90 * 1000);",
      "                var recent = isValid && (now - lastSeen) < (10 * 60 * 1000);"],
     "                var recent = isValid && (now - lastSeen) < (60 * 60 * 1000);"),
    ("C. limite de sinal no futuro",
     ["                var isValid = !isNaN(lastSeen) && lastSeen > 0 && lastSeen < (now + 90 * 1000); // não pode ser futuro"],
     "                var isValid = !isNaN(lastSeen) && lastSeen > 0 && lastSeen < (now + 60 * 60 * 1000); // não pode ser futuro"),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-29-bloqueio-60min-como-era.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    found = []
    for label, options, new in SITES:
        hit = None
        for old in options:
            c = text.count(old)
            if c == 1:
                hit = old
                break
            if c > 1:
                print(f"{label}: encontrado {c}x (esperado: 1x)")
                print(f"ABORTADO em '{label}'. Nada foi alterado.")
                return 2
        if hit is None:
            print(f"{label}: nao encontrado (nem 90s nem 10 min)")
            print(f"ABORTADO em '{label}'. Nada foi alterado.")
            return 2
        print(f"{label}: encontrado 1x (esperado: 1x)")
        found.append((label, hit, new))

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    for label, old, new in found:
        text = text.replace(old, new, 1)
        print(f"Aplicado: {label} -> 60 minutos")

    target.write_text(text, encoding="utf-8")
    print("Patch-29 aplicado.")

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
    print("1. Navegador A logado. Navegador B tenta entrar na")
    print("   mesma conta: tem que ser barrado com 'ja esta")
    print("   online em outro dispositivo'.")
    print("2. Aperta SAIR no A e entra com o B na mesma hora:")
    print("   tem que entrar direto.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
