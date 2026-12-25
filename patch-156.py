# PATCH-156: Queda justa - aviso, pausa e 60s pra voltar
# Oponente caiu: aviso com contador, relogio pausa.
# Voltou: retoma. 60s sem voltar ou 3a queda: W.O.
# Exige o patch-155.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        // VIGIA W.O.: confere o sinal do oponente a cada 5s,
        // mesmo se nenhum snapshot novo chegar.
        if (window._woInterval) clearInterval(window._woInterval);
        window._woInterval = setInterval(function() {
          if (!salaAtual || !isOnlineMode || G.over) return;
          var _d = window._ultimoSnapshotSala;
          if (!_d || _d.status !== 'em_andamento') return;
          var _ls = (nomeJogador === G.p1Name) ? _d.lastSeen2 : _d.lastSeen1;
          if (_ls && _ls > 0 && Date.now() - _ls > 30000) {
            G.over = true;
            if (window._hbInterval) clearInterval(window._hbInterval);
            if (window._woInterval) clearInterval(window._woInterval);
            db.collection('salas').doc(salaAtual).update({ status: 'finalizada', vencedor: nomeJogador }).catch(function(){});
            if (typeof showWinOverlay === 'function') showWinOverlay('🏆 Vitória por W.O.!<span class="sub">Oponente desconectou</span>', nomeJogador === G.p1Name ? 0 : 1);
          }
        }, 5000);"""
A2="""        // QUEDA JUSTA: oponente sem sinal ha 15s = caiu.
        // Aviso com contador, relogio pausado, 60s pra
        // reconectar. Nao voltou ou 3a queda: W.O.
        window._oppCaiu = false; window._quedasOpp = 0;
        if (window._woInterval) clearInterval(window._woInterval);
        window._woInterval = setInterval(function() {
          if (!salaAtual || !isOnlineMode || G.over) return;
          var _d = window._ultimoSnapshotSala;
          if (!_d || _d.status !== 'em_andamento') return;
          var _ls = (nomeJogador === G.p1Name) ? _d.lastSeen2 : _d.lastSeen1;
          if (!_ls || _ls <= 0) return;
          var _semSinal = Date.now() - _ls;
          function _wo() {
            G.over = true;
            if (window._hbInterval) clearInterval(window._hbInterval);
            if (window._woInterval) clearInterval(window._woInterval);
            db.collection('salas').doc(salaAtual).update({ status: 'finalizada', vencedor: nomeJogador }).catch(function(){});
            if (typeof showWinOverlay === 'function') showWinOverlay('🏆 Vitória por W.O.!<span class="sub">Oponente não reconectou</span>', nomeJogador === G.p1Name ? 0 : 1);
          }
          if (_semSinal > 15000 && !window._oppCaiu) {
            window._oppCaiu = true;
            window._quedasOpp++;
            if (window._quedasOpp > 2) { _wo(); return; }
            if (typeof stopTimer === 'function') stopTimer();
            if (typeof avisoDesafio === 'function') avisoDesafio('⚠️ Oponente desconectou. Aguardando reconexão...');
          }
          if (window._oppCaiu && _semSinal > 15000) {
            var _restam = 60 - Math.floor((_semSinal - 15000) / 1000);
            if (_restam <= 0) { _wo(); return; }
            if (typeof st === 'function') st('⚠️ Oponente desconectou — aguardando reconexão: ' + _restam + 's');
          }
          if (window._oppCaiu && _semSinal <= 15000) {
            window._oppCaiu = false;
            if (typeof avisoDesafio === 'function') avisoDesafio('✅ Oponente reconectou. Partida retomada!');
            if (typeof startTimer === 'function') startTimer();
          }
        }, 1000);"""
B1="""          // DETECÇÃO DE DESCONEXÃO (30s sem sinal = W.O.)
          var _lsOpp = _souP1 ? novoData.lastSeen2 : novoData.lastSeen1;
          if (_lsOpp && _lsOpp > 0 && (Date.now() - _lsOpp > 30000)) {
            var _meuIdx = _souP1 ? 0 : 1;
            db.collection('salas').doc(salald).update({
              status: 'finalizada',
              vencedor: nomeJogador
            }).catch(function(){});
            if (!G.over) {
              G.over = true;
              if (window._hbInterval) clearInterval(window._hbInterval);
              if (typeof showWinOverlay === 'function') {
                showWinOverlay('🏆 Vitória por W.O.!<span class="sub">Oponente desconectou</span>', _meuIdx);
              }
            }
            return;
          }
"""
B2=""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'QUEDA JUSTA' in js:
    print('PATCH-156 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
ck=[(n,js.count(a)) for n,a,b in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-156 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
