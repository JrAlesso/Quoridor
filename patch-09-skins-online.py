#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 09 — Skins no modo Online: os dois veem a skin do outro
Quoridor Online — script.js

Requer: patch-01 a patch-08 ja aplicados, nesta ordem.

SINTOMA:
  O jogador que tem skin ve a skin no tabuleiro, mas o
  oponente nao ve. Ambos devem ver a skin que cada jogador
  estiver usando.

CAUSA (confirmada no codigo):
  1. drawPawn() so aplicava skin para o peao 0, e so com a
     skin LOCAL do espectador:
       if (p === 0 && currentUser) skinId = getStats().equippedSkin
       if (skin && p === 0) { desenha skin }
     No Online, o jogador 1 nunca recebia skin, e o jogador 0
     recebia a skin de quem estava olhando — nao de quem era
     o dono do peao. Ex.: voce, jogador 1 com skin Dragao,
     via seu peao Dragao; o oponente via seu peao classico,
     porque na tela dele o drawPawn usava a skin DELE.
  2. A sala no Firestore nao guardava skin nenhuma: criarSala,
     entrarSala e enviarJogadaOnline nao mandavam skin, e
     aplicarEstadoSala nao lia. Nao tinha como o outro lado
     saber qual skin voce estava usando.
  3. Os wrappers de skin de bandeira e de ocultar numero
     tinham o mesmo problema: so peao 0, so skin local.

CORRECAO (so skins Online, 8 pontos):
  A. criarSala() guarda skin1 (minha skin) e skin2='classic'.
  B. entrarSala() manda skin2 (minha skin, como jogador 2).
  C. enviarJogadaOnline() manda skin1/skin2 a cada jogada,
     atualizando a minha posicao com a minha skin atual.
  D. aplicarEstadoSala() le skin1/skin2 e guarda em
     window.onlineSkins = [skin1, skin2].
  E. drawPawn() base: no Online, usa window.onlineSkins[p]
     para os dois peoes; offline mantem o comportamento antigo.
  F. drawPawn() base: desenha a skin se p===0 OU se a skin
     nao for 'classic'. Assim o jogador 2 com skin nao-classica
     aparece com a skin, e o jogador 2 com 'classic' mantem
     o peao azul padrao (e nao vira marrom da skin classic).
  G. Wrappers de bandeira (2x): usam onlineSkins[p] no Online,
     senao mantem o comportamento antigo.
  H. Wrapper ocultar-numero: suprime o numero por peao, com
     a skin DAQUELE peao no Online, e nao com a skin do
     espectador para os dois peoes.

  Salas antigas, sem skin1/skin2, mostram 'classic' para o
  outro lado ate a primeira jogada enviar as skins — crie
  uma sala nova para testar.

  Nao muda: compra/equipar skin, precos, regras, IA, nem
  o modo offline / local.

USO (no Termux, na pasta do jogo, depois do patch-08):
  python3 patch-09-skins-online.py script.js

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
        "A. criarSala guarda skin1/skin2",
        "        jogador2: '',\n        status: 'esperando',\n        turno: 0,\n        turnoInicio: Date.now(),\n        rodadas: config.rounds,\n        tempo: config.time,",
        "        jogador2: '',\n        status: 'esperando',\n        turno: 0,\n        turnoInicio: Date.now(),\n        rodadas: config.rounds,\n        tempo: config.time,\n        skin1: (typeof getStats === 'function' ? getStats().equippedSkin : 'classic') || 'classic',\n        skin2: 'classic',",
    ),
    (
        "B. entrarSala manda skin2",
        "        salaRef.update({ jogador2: nomeJogador, status: 'em_andamento', lastSeen2: Date.now(), turnoInicio: Date.now() })",
        "        salaRef.update({ jogador2: nomeJogador, status: 'em_andamento', lastSeen2: Date.now(), turnoInicio: Date.now(), skin2: (typeof getStats === 'function' ? getStats().equippedSkin : 'classic') || 'classic' })",
    ),
    (
        "C1. enviarJogadaOnline calcula skins",
        "      var turno = G.turn;\n      var update = {",
        "      var _skinsOnline = (window.onlineSkins && window.onlineSkins.length === 2) ? window.onlineSkins.slice() : ['classic', 'classic'];\n      if (typeof G.meuIndice === 'number') _skinsOnline[G.meuIndice] = (typeof getStats === 'function' ? getStats().equippedSkin : 'classic') || 'classic';\n      var turno = G.turn;\n      var update = {",
    ),
    (
        "C2. enviarJogadaOnline manda skin1/skin2",
        "        rodadas: config.rounds,\n        tempo: config.time,\n        rodada: currentRound\n      };",
        "        rodadas: config.rounds,\n        tempo: config.time,\n        rodada: currentRound,\n        skin1: _skinsOnline[0],\n        skin2: _skinsOnline[1]\n      };",
    ),
    (
        "D. aplicarEstadoSala le skin1/skin2",
        "      if (typeof updateWallIndicators === 'function') updateWallIndicators();",
        "      // SKINS ONLINE: guarda a skin de cada jogador, para os dois\n      // verem a skin do outro. Sem isso, drawPawn usava so a skin\n      // local do espectador, e so para o peao 0.\n      if (typeof data.skin1 === 'string' || typeof data.skin2 === 'string') { window.onlineSkins = [data.skin1 || 'classic', data.skin2 || 'classic']; }\n      if (typeof updateWallIndicators === 'function') updateWallIndicators();",
    ),
    (
        "E. drawPawn usa onlineSkins no Online",
        "    function drawPawn(p, x, y, rad, active, rotateText) {\n      var skinId = null;\n      if (p === 0 && currentUser) {\n        var stats = getStats();\n        skinId = stats.equippedSkin || 'classic';\n      }",
        "    function drawPawn(p, x, y, rad, active, rotateText) {\n      var skinId = null;\n      if (typeof isOnlineMode !== 'undefined' && isOnlineMode && window.onlineSkins && window.onlineSkins[p]) {\n        skinId = window.onlineSkins[p];\n      } else if (p === 0 && currentUser) {\n        var stats = getStats();\n        skinId = stats.equippedSkin || 'classic';\n      }",
    ),
    (
        "F. drawPawn desenha skin nao-classica para os 2 peoes",
        "      if (skin && p === 0) {",
        "      if (skin && (p === 0 || skinId !== 'classic')) {",
    ),
    (
        "H. ocultar-numero usa a skin daquele peao",
        "            var skinId = getEquippedSkinId();\n            var ocultar = (skinId && skinId !== 'classic');",
        "            var skinId = (typeof window !== 'undefined' && window.onlineSkins && window.onlineSkins[p]) ? window.onlineSkins[p] : getEquippedSkinId();\n            var ocultar = (skinId && skinId !== 'classic');",
    ),
]

# G: 2 ocorrencias (wrappers de bandeira)
OLD_G = "            if (p === 0 && currentUser) {\n                var stats = getStats();\n                skin = SKINS.find(function(s) { return s.id === stats.equippedSkin; });\n            }"
NEW_G = "            var _sidOnline = (typeof window !== 'undefined' && window.onlineSkins && window.onlineSkins[p]) ? window.onlineSkins[p] : null;\n            if (_sidOnline) {\n                skin = SKINS.find(function(s) { return s.id === _sidOnline; });\n            } else if (p === 0 && currentUser) {\n                var stats = getStats();\n                skin = SKINS.find(function(s) { return s.id === stats.equippedSkin; });\n            }"

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-09-skins-online.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01 a patch-08 ja foram aplicados, nesta ordem.")
            return 2

    count_g = text.count(OLD_G)
    print(f"G. wrappers de bandeira usam onlineSkins: encontrado {count_g}x (esperado: 2x)")
    if count_g != 2:
        print("ABORTADO em 'G'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    for name, old, new in PATCHES:
        text = text.replace(old, new, 1)
        print(f"Aplicado: {name}")

    text = text.replace(OLD_G, NEW_G)
    print("Aplicado: G. wrappers de bandeira usam onlineSkins (2x)")

    target.write_text(text, encoding="utf-8")
    print("Patch-09 aplicado.")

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

    print("Pronto. Teste: crie uma sala NOVA, com cada jogador usando")
    print("uma skin diferente. Os dois devem ver a skin do outro no")
    print("tabuleiro, nao so a propria.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
