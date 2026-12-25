# PATCH-152: Rodadas online sincronizam
# Sala so finaliza quando a serie acaba. Fim de rodada
# avisa o outro lado e a proxima rodada continua.
# Exige o patch-151.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      if (G.over || (G.pos[0][0] === 0) || (G.pos[1][0] === 8)) {
        update.status = 'finalizada';
        update.vencedor = (G.pos[0][0] === 0) ? G.p1Name : G.p2Name;
      }"""
A2="""      if (G.over || (G.pos[0][0] === 0) || (G.pos[1][0] === 8)) {
        var _vencRod = (G.pos[0][0] === 0) ? G.p1Name : G.p2Name;
        var _needed = Math.floor(config.rounds / 2) + 1;
        update.vencedorRodada = _vencRod;
        if (currentRound >= config.rounds || scores[0] >= _needed || scores[1] >= _needed) {
          update.status = 'finalizada';
          update.vencedor = scores[0] > scores[1] ? G.p1Name : scores[1] > scores[0] ? G.p2Name : _vencRod;
        } else {
          update.status = 'em_andamento';
        }
      }"""
B1="""            try { db.collection('salas').doc(salaAtual).update({ status: 'finalizada', vencedor: nomeVencedor }).catch(function(){}); } catch (e) {}"""
B2="""            try { var _neededT = Math.floor(config.rounds / 2) + 1; var _fimSerie = currentRound >= config.rounds || scores[0] >= _neededT || scores[1] >= _neededT; db.collection('salas').doc(salaAtual).update(_fimSerie ? { status: 'finalizada', vencedor: scores[0] > scores[1] ? G.p1Name : scores[1] > scores[0] ? G.p2Name : nomeVencedor, vencedorRodada: nomeVencedor, placar: scores.slice(), rodada: currentRound } : { status: 'em_andamento', vencedorRodada: nomeVencedor, placar: scores.slice(), rodada: currentRound }).catch(function(){}); } catch (e) {}"""
C1="""        if (novoData.status === 'finalizada') {
          if (!G.over) {"""
C2="""        if (novoData.status === 'finalizada') {
          if (novoData.placar && novoData.placar.length === 2) { scores = novoData.placar.slice(); if (typeof atualizarPlacar === 'function') atualizarPlacar(); }
          if (!G.over) {"""
D1="""          if (novoData.emote) mostrarEmote(novoData.emote);
          aplicarEstadoSala(novoData);"""
D2="""          if (novoData.emote) mostrarEmote(novoData.emote);
          aplicarEstadoSala(novoData);
          if (novoData.vencedorRodada && !G.over) {
            var _chaveRod = novoData.rodada + '|' + (novoData.placar || []).join('-') + '|' + novoData.vencedorRodada;
            if (window._rodadaVista !== _chaveRod) {
              window._rodadaVista = _chaveRod;
              G.over = true;
              var _idxRod = novoData.vencedorRodada === G.p1Name ? 0 : 1;
              if (typeof showWinOverlay === 'function') showWinOverlay('◈ ' + novoData.vencedorRodada + ' vence a rodada!', _idxRod);
            }
          }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'update.vencedorRodada = _vencRod;' in js:
    print('PATCH-152 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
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
print('PATCH-152 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
