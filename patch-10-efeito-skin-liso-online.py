#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 10 — Efeito da skin roda liso para o oponente
Quoridor Online — script.js

Requer: patch-01 a patch-09 ja aplicados, nesta ordem.

SINTOMA:
  Depois do patch-09, os dois veem a skin do outro, mas o
  efeito da skin (fogo, dragao, buraco negro, etc.) trava
  no lado do oponente: roda lento, com delay, como queda
  de FPS. No lado do dono da skin o efeito roda liso.

CAUSA (confirmada no codigo):
  O efeito da skin e animado pelo tempo (time = Date.now()),
  dentro de drawPawn(), mas o tabuleiro so e redesenhado
  a cada frame quando o loop() decide que precisa:
    var needDraw = G.over || G.hoverNode || G.iaThinking;
    if (!needDraw && currentUser) {
      var eq = getStats().equippedSkin;   // SO A MINHA SKIN
      var sk = SKINS.find(... eq ...);
      if (sk && (lendaria || rara)) needDraw = true;
    }
    if (needDraw) draw();
  Ou seja, o loop so animava se a MINHA skin fosse lendaria
  ou rara. Quem tinha a skin via o efeito liso, porque o
  proprio loop dele rodava a 60fps. O oponente, com skin
  classica, tinha needDraw = false, e o tabuleiro so era
  redesenhado quando acontecia alguma coisa (jogada, snapshot,
  mouse). Entre um redesenho e outro o `time` pulava varios
  segundos, e o efeito parecia travar / dar saltos.

CORRECAO (1 trecho):
  O loop() passa a olhar tambem as skins do Online
  (window.onlineSkins, sincronizadas pelo patch-09).
  Se QUALQUER um dos dois jogadores estiver com skin
  lendaria ou rara, needDraw = true e o tabuleiro e
  redesenhado a cada frame nos dois lados.

  Nao muda: skins, efeitos, regras, IA, timer, nem o
  modo offline / local. Quando ninguem tem skin animada,
  o loop continua parado, como antes.

USO (no Termux, na pasta do jogo, depois do patch-09):
  python3 patch-10-efeito-skin-liso-online.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se o trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

OLD = """function loop() {
      drawAnimatedPreviews();
      var needDraw = G.over || G.hoverNode || G.iaThinking;
      if (!needDraw && currentUser) {
        var eq = getStats().equippedSkin;
        var sk = SKINS.find(function(s){ return s.id === eq; });
        if (sk && (sk.raridade === 'lendaria' || sk.raridade === 'rara')) needDraw = true;
      }"""

NEW = """function loop() {
      drawAnimatedPreviews();
      var needDraw = G.over || G.hoverNode || G.iaThinking;
      if (!needDraw && currentUser) {
        var eq = getStats().equippedSkin;
        var sk = SKINS.find(function(s){ return s.id === eq; });
        if (sk && (sk.raridade === 'lendaria' || sk.raridade === 'rara')) needDraw = true;
      }
      // EFEITO ONLINE: anima tambem se a skin do OUTRO jogador
      // for lendaria/rara. Antes so olhava a minha skin, entao o
      // oponente via o efeito travado, redesenhado so em jogadas.
      if (!needDraw && typeof window !== 'undefined' && window.onlineSkins) {
        for (var _i = 0; _i < window.onlineSkins.length; _i++) {
          var _sid = window.onlineSkins[_i];
          var _sk = SKINS.find(function(s){ return s.id === _sid; });
          if (_sk && (_sk.raridade === 'lendaria' || _sk.raridade === 'rara')) { needDraw = true; break; }
        }
      }"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-10-efeito-skin-liso-online.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    count = text.count(OLD)
    print(f"loop() animacao da skin: encontrado {count}x (esperado: 1x)")
    if count != 1:
        print("ABORTADO. Nada foi alterado.")
        print("Confira se o patch-01 a patch-09 ja foram aplicados, nesta ordem.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD, NEW, 1)
    print("Aplicado: loop() anima tambem com a skin do oponente")

    target.write_text(text, encoding="utf-8")
    print("Patch-10 aplicado.")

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

    print("Pronto. Teste: sala NOVA, um jogador com skin lendaria")
    print("ou rara. Nos dois celulares o efeito tem que rodar liso,")
    print("sem travar, igual ao dono da skin ve.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
