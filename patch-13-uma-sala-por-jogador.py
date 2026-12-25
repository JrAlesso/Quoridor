#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Patch cirurgico 13 — Uma sala por jogador, sem W.O. falso
Quoridor Online — script.js

Requer: patch-01 a patch-12 ja aplicados, nesta ordem.

SINTOMA:
  O jogador consegue criar varias salas. Quando o oponente
  entra numa delas, da W.O. automaticamente.

CAUSA (confirmada no codigo):
  1. Nao havia limite: o botao "Criar Sala" criava uma sala
     nova a cada clique, sem checar se o jogador ja tinha
     uma aberta. Cada criarSala() trocava salaAtual e o
     listener onSnapshot para a sala mais nova. As salas
     antigas ficavam orfas na lista, sem ninguem ouvindo.
  2. Enquanto aguardava, o criador NAO mandava heartbeat:
     lastSeen1 ficava parado na hora da criacao. O jogo do
     oponente declara W.O. quando lastSeen do outro lado
     passa de 30s. Entao, se o oponente entrasse numa sala
     criada ha mais de 30s (ou numa sala orfa, sem ninguem),
     ele vencia por W.O. na hora, sem jogar.
  3. Fechar o overlay da sala nao apagava a sala: ela ficava
     'esperando' para sempre, pronta para dar W.O. em quem
     entrasse.

CORRECAO (3 pontos):
  A. Botao "Criar Sala": antes de criar, checa se o jogador
     ja esta numa sala/partida (local) e se ja tem uma sala
     aberta no Firestore (jogador1 == ele, status esperando
     ou em_andamento). Se tiver, mostra a mensagem e NAO
     cria outra:
       "❌ Você já tem uma sala aberta. Aguarde um oponente entrar."
     Se a consulta ao Firestore falhar, cria normalmente,
     para nao travar a criacao por erro de rede.
  B. criarSala(): enquanto aguarda oponente, manda heartbeat
     a cada 10s atualizando lastSeen1. Assim o oponente nao
     declara W.O. falso so porque esperou mais de 30s para
     entrar. O iniciarJogoOnline() ja fazia isso na partida;
     agora tambem vale na espera.
  C. fecharSalaOverlay(): ao fechar o overlay, se a sala
     ainda estiver 'esperando' e for minha, ela e apagada
     do Firestore. Sem isso, a sala ficaria orfa na lista
     e daria W.O. em quem entrasse depois. Fechou a sala,
     ela some — e ai posso criar outra.

  O patch-11 continua valendo: o criador nao consegue
  entrar na propria sala. Nao muda: entrar em sala de
  outro jogador, senha, nome da sala, placar, regras, IA.

USO (no Termux, na pasta do jogo, depois do patch-12):
  python3 patch-13-uma-sala-por-jogador.py script.js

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
        "A. botao Criar Sala bloqueia segunda sala",
        "      document.getElementById('btn-criar-sala').addEventListener('click', function() {\n        if (!currentUser) { alert('Faça login primeiro.'); return; }\n        var nomeSala = (document.getElementById('sala-nome-input').value || '').trim() || currentUser;\n        var senhaSala = (document.getElementById('sala-senha-input').value || '').trim();\n        criarSala(currentUser, senhaSala, nomeSala);\n      });",
        "      document.getElementById('btn-criar-sala').addEventListener('click', function() {\n        if (!currentUser) { alert('Faça login primeiro.'); return; }\n        var nomeSala = (document.getElementById('sala-nome-input').value || '').trim() || currentUser;\n        var senhaSala = (document.getElementById('sala-senha-input').value || '').trim();\n        // UMA SALA POR JOGADOR: se ja estou numa sala/partida,\n        // ou ja tenho uma sala aberta, nao cria outra.\n        if (isOnlineMode && salaAtual) {\n          document.getElementById('sala-status').textContent = '❌ Você já tem uma sala aberta. Aguarde um oponente entrar.';\n          return;\n        }\n        var _nomeSala = nomeSala, _senhaSala = senhaSala;\n        db.collection('salas').where('jogador1', '==', currentUser).get().then(function(_snap) {\n          var _jaTem = false;\n          _snap.forEach(function(_d) { var _st = _d.data().status; if (_st === 'esperando' || _st === 'em_andamento') _jaTem = true; });\n          if (_jaTem) {\n            document.getElementById('sala-status').textContent = '❌ Você já tem uma sala aberta. Aguarde um oponente entrar.';\n            return;\n          }\n          criarSala(currentUser, _senhaSala, _nomeSala);\n        }).catch(function() {\n          criarSala(currentUser, _senhaSala, _nomeSala);\n        });\n      });",
    ),
    (
        "B. criarSala manda heartbeat enquanto aguarda",
        "        G.p2Name = 'Aguardando...';\n        if (salaUnsubscribe) salaUnsubscribe();",
        "        G.p2Name = 'Aguardando...';\n        // HEARTBEAT ENQUANTO AGUARDA: sem isso, lastSeen1 ficava\n        // parado na criacao e, se o oponente entrasse depois de\n        // 30s, o jogo dele declarava W.O. na hora.\n        if (window._hbInterval) clearInterval(window._hbInterval);\n        window._hbInterval = setInterval(function() {\n          if (!salaAtual || !isOnlineMode) return;\n          db.collection('salas').doc(salaAtual).update({ lastSeen1: Date.now() }).catch(function(){});\n        }, 10000);\n        if (salaUnsubscribe) salaUnsubscribe();",
    ),
    (
        "C. fechar overlay apaga a sala ainda esperando",
        "      function fecharSalaOverlay() {\n        var overlay = document.getElementById('sala-overlay');\n        if (overlay) overlay.classList.remove('show');\n        if (typeof limparOnline === 'function') limparOnline();\n      }",
        "      function fecharSalaOverlay() {\n        var overlay = document.getElementById('sala-overlay');\n        if (overlay) overlay.classList.remove('show');\n        // Se eu fechei a minha sala ainda esperando, apaga ela\n        // para nao ficar orfa na lista (oponente entraria e daria W.O.).\n        if (typeof salaAtual !== 'undefined' && salaAtual && typeof isOnlineMode !== 'undefined' && isOnlineMode && currentUser) {\n          var _salaFechar = salaAtual;\n          db.collection('salas').doc(_salaFechar).get().then(function(_doc) {\n            if (_doc.exists && _doc.data().status === 'esperando' && _doc.data().jogador1 === currentUser) {\n              db.collection('salas').doc(_salaFechar).delete().catch(function(){});\n            }\n          }).catch(function(){});\n        }\n        if (typeof limparOnline === 'function') limparOnline();\n      }",
    ),
]

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("script.js")
    if not target.is_file():
        print(f"ERRO: nao achei {target}")
        print("Uso: python3 patch-13-uma-sala-por-jogador.py [caminho/script.js]")
        return 1

    text = target.read_text(encoding="utf-8", errors="ignore")
    print(f"Arquivo: {target} ({len(text.splitlines())} linhas)")

    for name, old, new in PATCHES:
        count = text.count(old)
        print(f"{name}: encontrado {count}x (esperado: 1x)")
        if count != 1:
            print(f"ABORTADO em '{name}'. Nada foi alterado.")
            print("Confira se o patch-01 a patch-12 ja foram aplicados, nesta ordem.")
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
    print("Patch-13 aplicado.")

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

    print("Pronto. Teste 1: crie uma sala e tente criar outra.")
    print("Tem que aparecer 'Você já tem uma sala aberta.' e nao")
    print("criar a segunda. Teste 2: crie uma sala, espere mais")
    print("de 30 segundos, e deixe o oponente entrar. Nao pode")
    print("dar W.O. — a partida tem que comecar normal.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
