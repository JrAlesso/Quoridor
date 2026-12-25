# PATCH-246: Credito ELO/moeda amarrado a sala finalizada uso unico
# Cliente grava stats.ultimoCreditoSala e marca credito1/credito2 na
# sala no MESMO batch das stats. Regras fase4 conferem com getAfter:
# repetir/alternar sala nao credita de novo.
# Ordem segura: aplicar/publicar este patch ANTES das regras fase4
# (sem fase4 o batch falha e o fallback salva como antes); depois
# publicar regras fase4 e testar partida online completa.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')

PARES=[]

# A: defaultUserStats
PARES.append(('A',
"        temporadaAtual: null\n",
"        temporadaAtual: null,\n        ultimoCreditoSala: null\n"))

# B: getStats (conta logada)
PARES.append(('B',
"temporadaAtual: s.temporadaAtual != null ? s.temporadaAtual : null}",
"temporadaAtual: s.temporadaAtual != null ? s.temporadaAtual : null, ultimoCreditoSala: s.ultimoCreditoSala || null}"))

# C: getStats (sem usuario)
PARES.append(('C',
"temporadaAtual:null};",
"temporadaAtual:null, ultimoCreditoSala:null};"))

# D: saveStats preserva o campo
PARES.append(('D',
"      if (stats.temporadaAtual !== undefined) userStats.temporadaAtual = stats.temporadaAtual != null ? stats.temporadaAtual : null;",
"      if (stats.temporadaAtual !== undefined) userStats.temporadaAtual = stats.temporadaAtual != null ? stats.temporadaAtual : null;\n      if (stats.ultimoCreditoSala !== undefined) userStats.ultimoCreditoSala = stats.ultimoCreditoSala || null;"))

# E: helper batch + limpar vencedor final antigo ao iniciar online
PARES.append(('E',
"      salaAtual = salald;\n      G.online = true;",
"""      salaAtual = salald;
      window._vencedorFinalNome = null;
      window._salaFinalId = null;
      window.gravarCreditoSala246 = function(statsCred, salaIdCred, indiceCred) {
        try {
          var _uidCred = firebase.auth().currentUser && firebase.auth().currentUser.uid;
          if (!_uidCred || !window.currentUserId || _uidCred !== window.currentUserId || !salaIdCred) return;
          var _campoCred = indiceCred === 0 ? 'credito1' : 'credito2';
          var _statsCred = JSON.parse(JSON.stringify(statsCred));
          var _tentarCred = function(nCred) {
            var _loteCred = db.batch();
            _loteCred.set(db.collection('users').doc(_uidCred), { username: currentUser, normalizedUsername: String(currentUser).toLowerCase(), stats: _statsCred, updatedAt: firebase.firestore.FieldValue.serverTimestamp() }, { merge: true });
            var _updCred = {}; _updCred[_campoCred] = true;
            _loteCred.update(db.collection('salas').doc(salaIdCred), _updCred);
            _loteCred.commit().catch(function() {
              if (nCred < 5) setTimeout(function() { _tentarCred(nCred + 1); }, 1000);
              else db.collection('users').doc(_uidCred).set({ stats: _statsCred, updatedAt: firebase.firestore.FieldValue.serverTimestamp() }, { merge: true }).catch(function(){});
            });
          };
          _tentarCred(0);
        } catch (eCred) {}
      };
      G.online = true;"""))

# F: snapshot finalizada guarda vencedor/sala reais
PARES.append(('F',
"        if (novoData.status === 'finalizada') {\n          window._serieEncerrada = true;",
"        if (novoData.status === 'finalizada') {\n          window._serieEncerrada = true;\n          window._vencedorFinalNome = novoData.vencedor || null;\n          window._salaFinalId = salald;"))

# G: W.O. guarda vencedor/sala reais
PARES.append(('G',
"            db.collection('salas').doc(salaAtual).update({ status: 'finalizada', vencedor: nomeJogador }).catch(function(){});",
"            window._vencedorFinalNome = nomeJogador;\n            window._salaFinalId = salaAtual;\n            db.collection('salas').doc(salaAtual).update({ status: 'finalizada', vencedor: nomeJogador }).catch(function(){});"))

# H: vencedor da serie = vencedor gravado na sala (desistir/W.O.
# em serie nao inverte pelo placar)
PARES.append(('H',
"          var winner = scores[0] > scores[1] ? 0 : scores[1] > scores[0] ? 1 : (typeof vencedor === 'number' && vencedor >= 0 ? vencedor : -1);",
"""          var winner = scores[0] > scores[1] ? 0 : scores[1] > scores[0] ? 1 : (typeof vencedor === 'number' && vencedor >= 0 ? vencedor : -1);
          if (typeof isOnlineMode !== 'undefined' && isOnlineMode && window._vencedorFinalNome) {
            if (window._vencedorFinalNome === G.p1Name) winner = 0;
            else if (window._vencedorFinalNome === G.p2Name) winner = 1;
          }"""))

# I: fim online normal grava ultimoCreditoSala + batch
PARES.append(('I',
"                saveStats(stats);\n                if (currentUser && typeof updateRankDisplay === 'function') updateRankDisplay(currentUser);",
"""                stats.ultimoCreditoSala = salaAtual || window._salaFinalId || stats.ultimoCreditoSala;
                saveStats(stats);
                if (window.gravarCreditoSala246) window.gravarCreditoSala246(stats, stats.ultimoCreditoSala, G.meuIndice);
                if (currentUser && typeof updateRankDisplay === 'function') updateRankDisplay(currentUser);"""))

# J: desistir online marca a sala nas stats (batch vai no then)
PARES.append(('J',
"""          if (_st.history.length > 100) _st.history.pop();
          saveStats(_st);
          try {
            var _uid = firebase.auth().currentUser && firebase.auth().currentUser.uid;
            if (_uid && window.currentUserId && _uid === window.currentUserId) db.collection('users').doc(_uid).set({ stats: _st, updatedAt: firebase.firestore.FieldValue.serverTimestamp() }, { merge: true }).catch(function(){});
          } catch (eUid) {}
        } catch (eSt) {}
        G.over = true;""",
"""          if (_st.history.length > 100) _st.history.pop();
          _st.ultimoCreditoSala = salaAtual;
          window._creditoDesistir246 = { stats: _st, sala: salaAtual, indice: G.meuIndice };
          saveStats(_st);
        } catch (eSt) {}
        G.over = true;"""))

# K: desistir so credita depois da sala finalizada no banco
PARES.append(('K',
"""        }).then(function() {
          // Card para quem desistiu, igual ao card de vitoria""",
"""        }).then(function() {
          if (window._creditoDesistir246 && window.gravarCreditoSala246) {
            window.gravarCreditoSala246(window._creditoDesistir246.stats, window._creditoDesistir246.sala, window._creditoDesistir246.indice);
            window._creditoDesistir246 = null;
          }
          // Card para quem desistiu, igual ao card de vitoria"""))

js=open(JS,encoding='utf-8').read()
if 'gravarCreditoSala246' in js:
    print('PATCH-246 ja aplicado. Nada foi alterado.');sys.exit(0)
for n,a,b in PARES: print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in PARES):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in PARES: js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-246 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
