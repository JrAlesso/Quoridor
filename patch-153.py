# PATCH-153: W.O. com timer local
# Confere o sinal do oponente a cada 5s mesmo sem
# snapshot novo. Exige o patch-152.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        var novoData = doc.data();"""
A2="""        var novoData = doc.data();
        window._ultimoSnapshotSala = novoData;"""
B1="""        // HEARTBEAT: atualiza lastSeen a cada 10s"""
B2="""        // VIGIA W.O.: confere o sinal do oponente a cada 5s,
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
        }, 5000);
        // HEARTBEAT: atualiza lastSeen a cada 10s"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'VIGIA W.O.' in js:
    print('PATCH-153 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-153 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
