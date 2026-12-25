# PATCH-250: vigia/logout param partida + desistir sem duplicar
# B10: expulsao do vigia e SAIR em partida trocavam pra login
# sem limparOnline/stopTimer/reset: heartbeat da sala seguia
# vivo (partida zumbi) e o oponente nunca ganhava W.O.
# B16: flag _desistirConfirmado resetava sincrona no callback,
# clique duplo cobrava -50 duas vezes (online e vs IA).
# Agora: helper pararPartida250 limpa timer/online/estado nos
# dois caminhos; _desistindo250 trava do confirmar ate concluir
# (timeout do card ou erro), segundo clique e ignorado.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function limparOnline() {"""
A2="""    // PATCH-250: para a partida de verdade (timer, heartbeat
    // da sala, listeners, estado) ao ser expulso/sair.
    window.pararPartida250 = function() {
      try { if (typeof stopTimer === 'function') stopTimer(); } catch (eP1) {}
      try { limparOnline(); } catch (eP2) {}
      try { if (typeof resetAllGameState === 'function') resetAllGameState(); } catch (eP3) {}
      window._desistindo250 = false;
    };
    function limparOnline() {"""
B1="""                            currentUser = null;
                            window.currentUserId = null;
                            try { firebase.auth().signOut().catch(function () {}); } catch (eSO) {}"""
B2="""                            try { if (window.pararPartida250) window.pararPartida250(); } catch (eP250) {}
                            currentUser = null;
                            window.currentUserId = null;
                            try { firebase.auth().signOut().catch(function () {}); } catch (eSO) {}"""
C1="""        logoutUser = async function () {
            // Desliga o vigia antes de apagar, para nao se expulsar."""
C2="""        logoutUser = async function () {
            // PATCH-250: SAIR em partida para timer/heartbeat/estado.
            try { if (window.pararPartida250) window.pararPartida250(); } catch (eP250b) {}
            // Desliga o vigia antes de apagar, para nao se expulsar."""
D1="""      function desistirPartida() {
        if (G.vsIA && !isOnlineMode) {
          if (typeof window.confirmarAcaoJogo === 'function') window.confirmarAcaoJogo('Desistir da partida?', 'Desistir não é opção: você perderá a partida e -50 de ELO.', 'Desistir', function(){"""
D2="""      function desistirPartida() {
        if (window._desistindo250) return;
        if (G.vsIA && !isOnlineMode) {
          if (typeof window.confirmarAcaoJogo === 'function') window.confirmarAcaoJogo('Desistir da partida?', 'Desistir não é opção: você perderá a partida e -50 de ELO.', 'Desistir', function(){
            if (window._desistindo250) return;
            window._desistindo250 = true;"""
E1="""            setTimeout(function(){
              document.getElementById('win-overlay').classList.remove('show');
              document.getElementById('btn-close-win').style.display = 'none';
              goToLobby();
            }, 3500);"""
E2="""            setTimeout(function(){
              document.getElementById('win-overlay').classList.remove('show');
              document.getElementById('btn-close-win').style.display = 'none';
              window._desistindo250 = false;
              goToLobby();
            }, 3500);"""
F1="""        if (!window._desistirConfirmado) { if (typeof window.confirmarAcaoJogo === 'function') window.confirmarAcaoJogo('Desistir da partida?', 'Você perderá a partida e -50 de ELO. O oponente vence na hora.', 'Desistir', function(){ window._desistirConfirmado = true; desistirPartida(); window._desistirConfirmado = false; }); return; }"""
F2="""        if (!window._desistirConfirmado) { if (typeof window.confirmarAcaoJogo === 'function') window.confirmarAcaoJogo('Desistir da partida?', 'Você perderá a partida e -50 de ELO. O oponente vence na hora.', 'Desistir', function(){ if (window._desistindo250) return; window._desistindo250 = true; window._desistirConfirmado = true; desistirPartida(); }); return; }
        window._desistirConfirmado = false;"""
G1="""          setTimeout(function() {
            document.getElementById('win-overlay').classList.remove('show');
            document.getElementById('btn-close-win').style.display = 'none';
            if (typeof limparOnline === 'function') limparOnline();
            if (typeof goToLobby === 'function') goToLobby();
          }, 3500);
        }).catch(function(e) {
          window.avisoJogo('Erro ao desistir: ' + e.message);
        });"""
G2="""          setTimeout(function() {
            document.getElementById('win-overlay').classList.remove('show');
            document.getElementById('btn-close-win').style.display = 'none';
            window._desistindo250 = false;
            if (typeof limparOnline === 'function') limparOnline();
            if (typeof goToLobby === 'function') goToLobby();
          }, 3500);
        }).catch(function(e) {
          window._desistindo250 = false;
          window.avisoJogo('Erro ao desistir: ' + e.message);
        });"""
js=open(JS,encoding='utf-8').read()
if 'pararPartida250' in js:
    print('PATCH-250 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2),('G',G1,G2)]
for n,a,b in pares: print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares: js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-250 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
