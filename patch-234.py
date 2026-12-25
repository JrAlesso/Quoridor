# PATCH-234: Menu vs IA so DESISTIR
# Parede da IA nao tem desfazer; menu limpo.
# Exige o patch-233.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      window._paredePendente = { r: r, c: c, ori: ori, turno: G.turn };
      mostrarBotaoDesfazerParede(3);"""
A2="""      if (G.vsIA && G.turn === 1) {
        setMode('move'); nextTurn();
        selectPawn(G.pos[G.turn][0], G.pos[G.turn][1]);
        updateWallIndicators(); draw();
        return;
      }
      window._paredePendente = { r: r, c: c, ori: ori, turno: G.turn };
      mostrarBotaoDesfazerParede(3);"""
B1="""      function desistirPartida() {
        if (!isOnlineMode || !salaAtual || !G.online) return;"""
B2="""      function desistirPartida() {
        if (G.vsIA && !isOnlineMode) {
          if (typeof window.confirmarAcaoJogo === 'function') window.confirmarAcaoJogo('Desistir da partida?', 'Desistir não é opção: você perderá a partida e -50 de ELO.', 'Desistir', function(){
            document.getElementById('menu-dropdown').classList.remove('show');
            try {
              var _st = getStats();
              _st.rankPoints = Math.max(0, (_st.rankPoints || 0) - 50);
              _st.games = (_st.games || 0) + 1;
              _st.losses = (_st.losses || 0) + 1;
              _st.streak = 0;
              if (!Array.isArray(_st.history)) _st.history = [];
              _st.history.unshift({ date: Date.now(), mode: 'Computador', result: 'Derrota', points: -50, walls: 0, moves: 0, rounds: 1, time: 30, xp: 0 });
              if (_st.history.length > 100) _st.history.pop();
              saveStats(_st);
              var _uid = firebase.auth().currentUser && firebase.auth().currentUser.uid;
              if (_uid && window.currentUserId && _uid === window.currentUserId) db.collection('users').doc(_uid).set({ stats: _st, updatedAt: firebase.firestore.FieldValue.serverTimestamp() }, { merge: true }).catch(function(){});
            } catch (eSt) {}
            G.over = true; stopTimer();
            document.getElementById('win-message').innerHTML = '🏳️ Você desistiu<span class="sub">-50 ELO</span>';
            document.getElementById('win-overlay').classList.add('show');
            document.getElementById('btn-close-win').style.display = 'block';
            setTimeout(function(){
              document.getElementById('win-overlay').classList.remove('show');
              document.getElementById('btn-close-win').style.display = 'none';
              goToLobby();
            }, 3500);
          });
          return;
        }
        if (!isOnlineMode || !salaAtual || !G.online) return;"""
C1="""      var _bDes = document.getElementById('btnDesistir');
      if (_bDes) _bDes.style.display = _online ? 'block' : 'none';"""
C2="""      var _bDes = document.getElementById('btnDesistir');
      if (_bDes) _bDes.style.display = (_online || G.vsIA) ? 'block' : 'none';"""
D1="""      if (_btnReset) _btnReset.style.display = _online ? 'none' : '';"""
D2="""      if (_btnReset) _btnReset.style.display = (_online || G.vsIA) ? 'none' : '';"""
E1="""      if (_btnStats) _btnStats.style.display = _online ? 'none' : '';"""
E2="""      if (_btnStats) _btnStats.style.display = (_online || G.vsIA) ? 'none' : '';"""
F1="""      if (_btnBack) _btnBack.style.display = _online ? 'none' : '';"""
F2="""      if (_btnBack) _btnBack.style.display = (_online || G.vsIA) ? 'none' : '';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Desistir não é opção' in js:
    print('PATCH-234 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2)]
for n,a,b in pares:print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-234 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
