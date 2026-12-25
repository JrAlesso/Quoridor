#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 22 — Janela de 3s para desfazer parede errada
Quoridor Online — script.js

Requer: patch-01 a patch-21 ja aplicados, nesta ordem.
ATENCAO: esta versao do patch foi ajustada para o arquivo do
Alessandro, no qual o patch-08 foi rodado duas vezes e duplicou
a linha do `else if` no placeWall (e no doMove). O ponto C ja
leva essa duplicata em conta e a remove do placeWall ao aplicar
a janela de 3s. A duplicata que sobra no doMove e codigo morto
(nunca executa) e nao afeta o jogo.

PEDIDO DO ALESSANDRO:
  Jogador colocou uma parede sem querer num lugar errado: tem
  que aparecer um botao "DESFAZER" com contagem de 3s, e ele
  tem 3s para desfazer a parede indesejada. O oponente so ve
  a parede sendo posta quando acabam os 3s. O botao aparece
  abaixo do botao MENU e some quando acaba a contagem. So
  aparece quando joga uma parede. Movimento de peao continua
  como esta: avancou, nao tem desfazer, apenas para paredes.

COMO FUNCIONA:
  placeWall() aplica a parede localmente (o jogador ve), mas
  NAO passa o turno e NAO envia ao oponente ainda. Abre uma
  janela de 3s com o botao DESFAZER (3) abaixo do MENU.
    - Apertou DESFAZER: a parede some (paredes, dono e
      contagem restaurados), o turno continua sendo dele e
      o botao some. Nada foi enviado ao oponente.
    - Acabaram os 3s: o botao some, o turno passa e a parede
      e enviada — so agora o oponente a ve.
  Durante a janela, tocar no tabuleiro nao move o peao nem
  poe outra parede: ou desfaz, ou espera os 3s.
  O timer do turno continua correndo durante a janela, entao
  nao da para enrolar: os 3s descontam dos 30s da vez.
  Movimento de peao (doMove) nao muda nada: sem janela,
  sem desfazer.

  No modo local 2P os dois veem a mesma tela, entao a parede
  aparece na hora para os dois — mas o desfazer funciona do
  mesmo jeito. Contra a IA, a IA so joga depois dos 3s.

CORRECAO (4 pontos):
  A. placeWall(): guarda contra segunda jogada durante a
     janela (1x).
  B. doMove(): bloqueia movimento de peao durante a janela
     da parede (1x).
  C. placeWall(): fim da funcao vira a abertura da janela de
     3s, e anexa as funcoes novas: mostrar/esconder o botao,
     confirmarParede() e desfazerParedePendente() (1x).
  D. undo(): se houver parede pendente, limpa a janela antes
     de desfazer pelo menu (1x).

USO (no Termux, na pasta do jogo, depois do patch-21):
  python3 patch-22-desfazer-parede-3s.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---- A. placeWall: guarda contra segunda jogada na janela ----
OLD_A = """        // ONLINE: só joga na sua vez
        if (isOnlineMode && !euSouJogadorDaVez()) return;
      var r = ni-1, c = nj-1;"""
NEW_A = """        // ONLINE: só joga na sua vez
        if (isOnlineMode && !euSouJogadorDaVez()) return;
        if (window._paredePendente) { st('Confirme ou desfaça a parede'); return; }
      var r = ni-1, c = nj-1;"""

# ---- B. doMove: bloqueia peao durante a janela da parede ----
OLD_B = """        // ONLINE: só joga na sua vez
        if (isOnlineMode && !euSouJogadorDaVez()) return;
      if (G.turn === 0) seriesStats.userMoves++;"""
NEW_B = """        // ONLINE: só joga na sua vez
        if (isOnlineMode && !euSouJogadorDaVez()) return;
        if (window._paredePendente) { st('Confirme ou desfaça a parede'); return; }
      if (G.turn === 0) seriesStats.userMoves++;"""

# ---- C. placeWall: janela de 3s + funcoes novas ----
OLD_C = """      st('Parede! Restam ' + G.walls[G.turn]);
      checkWin();
      if (!G.over) {
        setMode('move'); nextTurn();
        if (G.vsIA && G.turn === 1 && !G.over) scheduleIA();
        else if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }
        else if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }
        else { selectPawn(G.pos[G.turn][0], G.pos[G.turn][1]); }
      }
      updateWallIndicators(); draw();
      if (isOnlineMode) enviarJogadaOnline({ type: "wall", r: r, c: c, ori: ori });
    }"""

NEW_C = """      st('Parede! Restam ' + G.walls[G.turn]);
      checkWin();
      updateWallIndicators(); draw();
      if (G.over) {
        if (isOnlineMode) enviarJogadaOnline({ type: "wall", r: r, c: c, ori: ori });
        return;
      }
      // JANELA DE 3s PARA DESFAZER A PAREDE: ela so passa a valer
      // (e so e enviada ao oponente no Online) quando a contagem
      // acaba. Movimento de peao nao tem janela, continua como era.
      window._paredePendente = { r: r, c: c, ori: ori, turno: G.turn };
      mostrarBotaoDesfazerParede(3);
    }
    function mostrarBotaoDesfazerParede(segundos) {
      var btn = document.getElementById('btnDesfazerParede');
      if (!btn) {
        btn = document.createElement('button');
        btn.id = 'btnDesfazerParede';
        btn.style.cssText = 'display:none;margin:6px auto 0;padding:10px 18px;border-radius:12px;border:1px solid rgba(233,69,96,0.5);background:rgba(233,69,96,0.15);color:#ff8fa3;font-weight:800;font-size:13px;cursor:pointer';
        btn.addEventListener('click', desfazerParedePendente);
        var mc = document.getElementById('menu-container');
        if (mc && mc.parentNode) mc.parentNode.insertBefore(btn, mc.nextSibling);
        else document.body.appendChild(btn);
      }
      var _restam = segundos;
      btn.textContent = 'DESFAZER (' + _restam + ')';
      btn.style.display = 'block';
      if (window._paredeInterval) clearInterval(window._paredeInterval);
      if (window._paredeTimer) clearTimeout(window._paredeTimer);
      window._paredeInterval = setInterval(function() {
        _restam--;
        if (_restam <= 0) { clearInterval(window._paredeInterval); return; }
        btn.textContent = 'DESFAZER (' + _restam + ')';
      }, 1000);
      window._paredeTimer = setTimeout(confirmarParede, 3000);
    }
    function esconderBotaoDesfazerParede() {
      if (window._paredeInterval) clearInterval(window._paredeInterval);
      if (window._paredeTimer) clearTimeout(window._paredeTimer);
      window._paredeInterval = null; window._paredeTimer = null;
      var btn = document.getElementById('btnDesfazerParede');
      if (btn) btn.style.display = 'none';
    }
    function confirmarParede() {
      var pend = window._paredePendente;
      if (!pend || !gameActive || G.over || matchFinished) { window._paredePendente = null; esconderBotaoDesfazerParede(); return; }
      window._paredePendente = null;
      esconderBotaoDesfazerParede();
      setMode('move'); nextTurn();
      if (G.vsIA && G.turn === 1 && !G.over) scheduleIA();
      else { selectPawn(G.pos[G.turn][0], G.pos[G.turn][1]); }
      updateWallIndicators(); draw();
      if (isOnlineMode) enviarJogadaOnline({ type: "wall", r: pend.r, c: pend.c, ori: pend.ori });
    }
    function desfazerParedePendente() {
      var pend = window._paredePendente;
      if (!pend) return;
      window._paredePendente = null;
      esconderBotaoDesfazerParede();
      var h = null;
      for (var i = G.hist.length - 1; i >= 0; i--) {
        if (G.hist[i].type === 'wall' && G.hist[i].r === pend.r && G.hist[i].c === pend.c && G.hist[i].ori === pend.ori) { h = G.hist.splice(i, 1)[0]; break; }
      }
      if (h) {
        G.walls = h.walls.slice(); G.wallOwnerH = h.owH.slice(); G.wallOwnerV = h.owV.slice();
        if (h.ori === 'H') G.pH = G.pH.filter(function(w){ return !(w[0] === h.r && w[1] === h.c); });
        else G.pV = G.pV.filter(function(w){ return !(w[0] === h.r && w[1] === h.c); });
        if (h.turn === 0) seriesStats.userWalls--;
      }
      G.turn = pend.turno;
      G.sel = null; G.moves = []; G.validH = []; G.validV = []; G.hoverNode = null;
      setMode('move');
      selectPawn(G.pos[G.turn][0], G.pos[G.turn][1]);
      st('Parede desfeita!');
      updateWallIndicators(); draw();
    }"""

# ---- D. undo(): limpa janela pendente antes de desfazer pelo menu ----
OLD_D = """    function undo() {
      if (!gameActive || G.over || matchFinished || !G.hist.length || G.iaThinking) return;"""
NEW_D = """    function undo() {
      if (!gameActive || G.over || matchFinished || !G.hist.length || G.iaThinking) return;
      if (window._paredePendente) { window._paredePendente = null; esconderBotaoDesfazerParede(); }"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-22-desfazer-parede-3s.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. guarda em placeWall: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    c_b = text.count(OLD_B)
    print(f"B. guarda em doMove: encontrado {c_b}x (esperado: 1x)")
    if c_b != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    c_c = text.count(OLD_C)
    print(f"C. janela de 3s: encontrado {c_c}x (esperado: 1x)")
    if c_c != 1:
        print("ABORTADO em 'C'. Nada foi alterado.")
        return 2

    c_d = text.count(OLD_D)
    print(f"D. undo limpa janela: encontrado {c_d}x (esperado: 1x)")
    if c_d != 1:
        print("ABORTADO em 'D'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. placeWall bloqueado durante a janela")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. peao bloqueado durante a janela")
    text = text.replace(OLD_C, NEW_C, 1)
    print("Aplicado: C. janela de 3s para desfazer a parede")
    text = text.replace(OLD_D, NEW_D, 1)
    print("Aplicado: D. undo do menu limpa a janela")

    target.write_text(text, encoding="utf-8")
    print("Patch-22 aplicado.")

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

    print("Pronto. Teste: coloca uma parede Online. Tem que aparecer")
    print("DESFAZER (3) abaixo do MENU. Aperta e a parede some, sem")
    print("o oponente ver. Espera os 3s e a parede aparece para o")
    print("oponente. Mover o peao continua sem desfazer.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
