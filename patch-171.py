# PATCH-171: Queda imediata
# Fechar/atualizar a pagina avisa a sala na hora: o outro
# lado pausa o relogio e conta os 60s sem esperar 15s.
# Exige o patch-170.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          var _ls = (nomeJogador === G.p1Name) ? _d.lastSeen2 : _d.lastSeen1;
          if (!_ls || _ls <= 0) return;
          var _semSinal = Date.now() - _ls;"""
A2="""          var _ls = (nomeJogador === G.p1Name) ? _d.lastSeen2 : _d.lastSeen1;
          var _caiuEm = (nomeJogador === G.p1Name) ? _d.desconectado2 : _d.desconectado1;
          if (_caiuEm && _caiuEm > 0 && (!_ls || _ls < _caiuEm)) _ls = _caiuEm - 15000;
          if (!_ls || _ls <= 0) return;
          var _semSinal = Date.now() - _ls;"""
B1="""        // HEARTBEAT: atualiza lastSeen a cada 10s
        var _souP1 = (nomeJogador === G.p1Name);"""
B2="""        // QUEDA IMEDIATA: fechar/atualizar avisa a sala na hora.
        if (window._quedaHandler) { window.removeEventListener('pagehide', window._quedaHandler); }
        window._quedaHandler = function() {
          if (!salaAtual || !isOnlineMode || G.over) return;
          var _updQ = {};
          var _souP1Q = (nomeJogador === G.p1Name);
          _updQ[_souP1Q ? 'desconectado1' : 'desconectado2'] = Date.now();
          _updQ[_souP1Q ? 'lastSeen1' : 'lastSeen2'] = 0;
          db.collection('salas').doc(salaAtual).update(_updQ).catch(function(){});
        };
        window.addEventListener('pagehide', window._quedaHandler);
        // HEARTBEAT: atualiza lastSeen a cada 10s
        var _souP1 = (nomeJogador === G.p1Name);"""
C1="""          var upd = {};
          upd[_souP1 ? 'lastSeen1' : 'lastSeen2'] = Date.now();"""
C2="""          var upd = {};
          upd[_souP1 ? 'lastSeen1' : 'lastSeen2'] = Date.now();
          upd[_souP1 ? 'desconectado1' : 'desconectado2'] = 0;"""
D1="""          var _assinatura = JSON.stringify([novoData.versao, novoData.turno, novoData.posicoes, novoData.paredesH, novoData.paredesV, novoData.placar, novoData.rodada, novoData.status, novoData.vencedorRodada]);"""
D2="""          var _assinatura = JSON.stringify([novoData.versao, novoData.turno, novoData.posicoes, novoData.paredesH, novoData.paredesV, novoData.placar, novoData.rodada, novoData.status, novoData.vencedorRodada, novoData.desconectado1, novoData.desconectado2, novoData.lastSeen1, novoData.lastSeen2]);"""
E1="""        window.addEventListener('pagehide', window._quedaHandler);"""
E2="""        window.addEventListener('pagehide', window._quedaHandler);
        var _updVolta = {};
        _updVolta[(nomeJogador === G.p1Name) ? 'lastSeen1' : 'lastSeen2'] = Date.now();
        _updVolta[(nomeJogador === G.p1Name) ? 'desconectado1' : 'desconectado2'] = 0;
        db.collection('salas').doc(salald).update(_updVolta).catch(function(){});"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_quedaHandler' in js:
    print('PATCH-171 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
ck=[(n,js.count(a)) for n,a,b in pares[:4]]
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
print('PATCH-171 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
