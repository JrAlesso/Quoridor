#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 20 — Menu online so com Desistir + Emote, e -50 por desistir
Quoridor Online — script.js

Requer: patch-01 a patch-19 ja aplicados, nesta ordem.

PROBLEMA 1 — menu online injusto:
  O menu (MENU ▼) mostrava DESFAZER, NOVO, ESTAT, MENU e DESISTIR.
  No Online, DESFAZER so desfaz local (sem enviar ao Firestore) e
  NOVO zera o placar so no proprio celular — os dois dessincronizam
  a partida e dao vantagem injusta. MENU (voltar ao lobby) era um
  segundo jeito de sair, alem do DESISTIR.
  Agora, no Online, o menu mostra SO: DESISTIR e EMOTE.
  No modo local e contra a IA, o menu continua como era.

PROBLEMA 2 — quem desiste nao perdia nada:
  desistirPartida() marcava a sala como finalizada com o oponente
  como vencedor e ia direto ao lobby. O oponente recebia o card
  de vitoria e o ELO dele, mas quem desistiu nao recebia perda
  nenhuma nem card nenhum: o limparOnline() cancelava o listener
  antes de qualquer fim de partida rodar do lado dele.
  Agora, quem desiste perde -50 de ELO na hora, conta a derrota
  (partidas +1, derrotas +1, sequencia zerada) e recebe um card
  "Voce desistiu -50 ELO", igual ao card de vitoria, antes de
  voltar ao lobby. O oponente continua recebendo a vitoria
  normal (+20 com ajuste, patch-19).
  O -50 e aplicado pelo PROPRIO jogador antes de sair, porque
  as regras do Firestore so deixam cada um escrever o proprio
  perfil — o oponente nao pode tirar ELO de ninguem.
  Limite: se o jogador fechar o aplicativo no meio da partida
  (sem apertar DESISTIR), nao ha cliente para aplicar o -50;
  o oponente ganha por W.O. do mesmo jeito, mas o -50 nao entra.
  Para fechar essa brecha seria preciso Cloud Functions.

PROBLEMA 3 — emotes:
  Nao existia nenhum emote. Agora sao 6, numero ideal para um
  jogo de tabuleiro rapido: cabem num unico seletor, dao para
  achar no meio da partida e cobrem o essencial sem toxicidade:
    Ola! / Haha! / Uau! / Boa jogada! / Que azar! / Bom jogo!
  O emote vai pela sala (Firestore) e aparece como aviso na tela
  do oponente por 2,5s. Anti-spam: 1 emote a cada 3 segundos.

CORRECAO (4 pontos):
  A. desistirPartida(): aplica -50 ELO + derrota no proprio perfil
     (local + Firestore), marca G.over, mostra o card de desistencia
     por 3,5s e so depois volta ao lobby (1x).
  B. updateUndoButtonVisibility(): no Online esconde DESFAZER, NOVO,
     ESTAT e MENU; mostra so DESISTIR e EMOTE. Cria o botao EMOTE
     e o seletor de 6 emotes, e as funcoes de enviar/mostrar emote
     (1x, funcao inteira substituida + funcoes novas anexadas).
  C. iniciarJogoOnline(): chama updateUndoButtonVisibility() ao
     entrar na partida, para o menu ja abrir certo no Online (1x).
  D. Listener da sala: quando chega um emote novo na sala, mostra
     o aviso na tela (1x).

  XP na desistencia: nenhum. Quem desiste e penalizado, nao
  recompensado — diferente da derrota jogada ate o fim, que
  continua dando +20 de XP.

USO (no Termux, na pasta do jogo, depois do patch-19):
  python3 patch-20-menu-online-desistir-emote.py script.js

  Faz backup automatico: script.js.bak_YYYYMMDD_HHMMSS
  Se algum trecho nao for encontrado na contagem esperada,
  aborta SEM alterar nada. Roda `node --check script.js` no fim.
"""
import sys
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

# ---- A. desistirPartida: -50 ELO + card ----
OLD_A = """      // DESISTIR da partida online
      function desistirPartida() {
        if (!isOnlineMode || !salaAtual || !G.online) return;
        if (!confirm('Tem certeza que deseja desistir? Você perderá a partida.')) return;
        var _souP1 = (G.meuIndice === 0);
        var _vencNome = _souP1 ? G.p2Name : G.p1Name;
        if (window._hbInterval) clearInterval(window._hbInterval);
        db.collection('salas').doc(salaAtual).update({
          status: 'finalizada',
          vencedor: _vencNome
        }).then(function() {
          if (typeof limparOnline === 'function') limparOnline();
          if (typeof goToLobby === 'function') goToLobby();
        }).catch(function(e) {
          alert('Erro ao desistir: ' + e.message);
        });
      }"""

NEW_A = """      // DESISTIR da partida online: -50 ELO + card avisando
      function desistirPartida() {
        if (!isOnlineMode || !salaAtual || !G.online) return;
        if (!confirm('Tem certeza que deseja desistir? Você perderá a partida e -50 de ELO.')) return;
        var _souP1 = (G.meuIndice === 0);
        var _vencNome = _souP1 ? G.p2Name : G.p1Name;
        if (window._hbInterval) clearInterval(window._hbInterval);
        // Penalidade aplicada pelo PROPRIO jogador antes de sair:
        // so o dono pode escrever o proprio perfil (regras do
        // Firestore), por isso o -50 e aqui, e nao no oponente.
        try {
          var _st = getStats();
          _st.rankPoints = Math.max(0, (_st.rankPoints || 0) - 50);
          _st.games = (_st.games || 0) + 1;
          _st.losses = (_st.losses || 0) + 1;
          _st.streak = 0;
          saveStats(_st);
          try {
            var _uid = firebase.auth().currentUser && firebase.auth().currentUser.uid;
            if (_uid) db.collection('users').doc(_uid).set({ stats: _st, updatedAt: firebase.firestore.FieldValue.serverTimestamp() }, { merge: true }).catch(function(){});
          } catch (eUid) {}
        } catch (eSt) {}
        G.over = true;
        stopTimer();
        db.collection('salas').doc(salaAtual).update({
          status: 'finalizada',
          vencedor: _vencNome
        }).then(function() {
          // Card para quem desistiu, igual ao card de vitoria
          document.getElementById('menu-dropdown').classList.remove('show');
          document.getElementById('win-message').innerHTML = '🏳️ Você desistiu<span class="sub">-50 ELO</span>';
          document.getElementById('win-overlay').classList.add('show');
          document.getElementById('btn-close-win').style.display = 'block';
          setTimeout(function() {
            document.getElementById('win-overlay').classList.remove('show');
            document.getElementById('btn-close-win').style.display = 'none';
            if (typeof limparOnline === 'function') limparOnline();
            if (typeof goToLobby === 'function') goToLobby();
          }, 3500);
        }).catch(function(e) {
          alert('Erro ao desistir: ' + e.message);
        });
      }"""

# ---- B. menu online: so Desistir + Emote ----
OLD_B = """    function updateUndoButtonVisibility() {
      var btnUndo = document.getElementById('btnUndo');
      if (btnUndo) btnUndo.style.display = G.vsIA ? 'none' : 'block';
      var _bDes = document.getElementById('btnDesistir');
      if (_bDes) _bDes.style.display = isOnlineMode ? 'block' : 'none';
      var _bDes = document.getElementById('btnDesistir');
      if (_bDes) _bDes.style.display = isOnlineMode ? 'block' : 'none';
    }"""

NEW_B = """    function updateUndoButtonVisibility() {
      var _online = (typeof isOnlineMode !== 'undefined' && isOnlineMode);
      var btnUndo = document.getElementById('btnUndo');
      if (btnUndo) btnUndo.style.display = _online ? 'none' : (G.vsIA ? 'none' : 'block');
      var _bDes = document.getElementById('btnDesistir');
      if (_bDes) _bDes.style.display = _online ? 'block' : 'none';
      // MENU ONLINE: so DESISTIR e EMOTE. DESFAZER e NOVO
      // dessincronizam a partida online; ESTAT e MENU saem.
      var _btnReset = document.getElementById('btnReset');
      if (_btnReset) _btnReset.style.display = _online ? 'none' : '';
      var _btnStats = document.getElementById('btnStats');
      if (_btnStats) _btnStats.style.display = _online ? 'none' : '';
      var _btnBack = document.getElementById('btnBackMenu');
      if (_btnBack) _btnBack.style.display = _online ? 'none' : '';
      criarBotaoEmote();
      var _btnEmote = document.getElementById('btnEmote');
      if (_btnEmote) _btnEmote.style.display = _online ? 'block' : 'none';
    }

    // EMOTES ONLINE: 6 emotes, enviados pela sala (Firestore)
    var EMOTES_ONLINE = [
      { emoji: '👋', texto: 'Olá!' },
      { emoji: '😂', texto: 'Haha!' },
      { emoji: '😮', texto: 'Uau!' },
      { emoji: '👍', texto: 'Boa jogada!' },
      { emoji: '😢', texto: 'Que azar!' },
      { emoji: '🏆', texto: 'Bom jogo!' }
    ];
    var _ultimoEmoteTs = 0;
    var _ultimoEmoteRecebido = 0;
    function criarBotaoEmote() {
      if (document.getElementById('btnEmote')) return;
      var dd = document.getElementById('menu-dropdown');
      if (!dd) return;
      var btn = document.createElement('button');
      btn.id = 'btnEmote';
      btn.className = 'btn-item';
      btn.textContent = 'EMOTE 😀';
      btn.style.display = 'none';
      btn.addEventListener('click', function(e) {
        e.stopPropagation();
        var picker = document.getElementById('emote-picker');
        if (picker) { picker.remove(); return; }
        picker = document.createElement('div');
        picker.id = 'emote-picker';
        picker.style.cssText = 'display:flex;flex-wrap:wrap;gap:6px;padding:8px;justify-content:center';
        EMOTES_ONLINE.forEach(function(em) {
          var b = document.createElement('button');
          b.textContent = em.emoji + ' ' + em.texto;
          b.style.cssText = 'padding:8px 10px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:rgba(212,163,115,0.12);color:#f0e6d3;font-weight:700;cursor:pointer';
          b.addEventListener('click', function() {
            enviarEmote(em);
            picker.remove();
            document.getElementById('menu-dropdown').classList.remove('show');
          });
          picker.appendChild(b);
        });
        dd.appendChild(picker);
      });
      dd.appendChild(btn);
    }
    function enviarEmote(em) {
      if (!isOnlineMode || !salaAtual) return;
      var agora = Date.now();
      if (agora - _ultimoEmoteTs < 3000) return;
      _ultimoEmoteTs = agora;
      db.collection('salas').doc(salaAtual).update({
        emote: { emoji: em.emoji, texto: em.texto, de: currentUser, ts: agora }
      }).catch(function(){});
    }
    function mostrarEmote(emote) {
      if (!emote || !emote.texto) return;
      if (emote.de === currentUser) return;
      if (emote.ts && emote.ts <= _ultimoEmoteRecebido) return;
      if (emote.ts && Date.now() - emote.ts > 10000) return;
      _ultimoEmoteRecebido = emote.ts || Date.now();
      var toast = document.getElementById('emote-toast');
      if (!toast) {
        toast = document.createElement('div');
        toast.id = 'emote-toast';
        toast.style.cssText = 'position:fixed;left:50%;bottom:90px;transform:translateX(-50%);z-index:9999;background:rgba(26,20,16,0.92);border:2px solid rgba(212,163,115,0.5);color:#f0e6d3;padding:10px 18px;border-radius:20px;font-size:15px;font-weight:800;pointer-events:none;white-space:nowrap';
        document.body.appendChild(toast);
      }
      toast.textContent = emote.emoji + ' ' + emote.de + ': ' + emote.texto;
      toast.style.display = 'block';
      if (window._emoteToastTimer) clearTimeout(window._emoteToastTimer);
      window._emoteToastTimer = setTimeout(function() { toast.style.display = 'none'; }, 2500);
    }"""

# ---- C. entrar na partida online ja ajusta o menu ----
OLD_C = """      aplicarEstadoSala(data);
      showScreen('game-screen');"""
NEW_C = """      aplicarEstadoSala(data);
      showScreen('game-screen');
      if (typeof updateUndoButtonVisibility === 'function') updateUndoButtonVisibility();"""

# ---- D. listener da sala mostra o emote recebido ----
OLD_D = "          aplicarEstadoSala(novoData);"
NEW_D = """          if (novoData.emote) mostrarEmote(novoData.emote);
          aplicarEstadoSala(novoData);"""

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-20-menu-online-desistir-emote.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    c_a = text.count(OLD_A)
    print(f"A. desistir -50 + card: encontrado {c_a}x (esperado: 1x)")
    if c_a != 1:
        print("ABORTADO em 'A'. Nada foi alterado.")
        return 2

    c_b = text.count(OLD_B)
    print(f"B. menu online + emotes: encontrado {c_b}x (esperado: 1x)")
    if c_b != 1:
        print("ABORTADO em 'B'. Nada foi alterado.")
        return 2

    c_c = text.count(OLD_C)
    print(f"C. menu ao entrar na partida: encontrado {c_c}x (esperado: 1x)")
    if c_c != 1:
        print("ABORTADO em 'C'. Nada foi alterado.")
        return 2

    c_d = text.count(OLD_D)
    print(f"D. emote recebido na sala: encontrado {c_d}x (esperado: 1x)")
    if c_d != 1:
        print("ABORTADO em 'D'. Nada foi alterado.")
        return 2

    backup = target.with_name(
        f"{target.name}.bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    shutil.copy2(target, backup)
    print(f"Backup criado: {backup}")

    text = text.replace(OLD_A, NEW_A, 1)
    print("Aplicado: A. desistir tira -50 e mostra o card")
    text = text.replace(OLD_B, NEW_B, 1)
    print("Aplicado: B. menu online so com Desistir + Emote")
    text = text.replace(OLD_C, NEW_C, 1)
    print("Aplicado: C. menu ajustado ao entrar na partida")
    text = text.replace(OLD_D, NEW_D, 1)
    print("Aplicado: D. emote do oponente aparece na tela")

    target.write_text(text, encoding="utf-8")
    print("Patch-20 aplicado.")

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

    print("Pronto. Teste com 2 celulares: no Online o menu so")
    print("mostra DESISTIR e EMOTE. Manda um emote e ve se aparece")
    print("no outro celular. Aperta DESISTIR: tem que aparecer o")
    print("card -50 ELO, e o oponente recebe a vitoria.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
