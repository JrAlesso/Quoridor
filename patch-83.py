# PATCH-83: Correcao da auditoria Q5 - aceitar ocupado perde o desafio
# Aceitar estando numa sala esperando (ou com desafio proprio
# pendente, incluindo desafio mutuo) perdia o desafio sem avisar
# quem desafiou. Agora aceitar sai da sala/desafio proprio e entra
# na partida do desafio. Se ja estiver em partida, recusa com o
# motivo em_partida em vez de sumir. Comecar outra partida tambem
# recusa os convites recebidos, avisando quem desafiou.
# Exige o patch-82.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function exibirDesafio(){"""
A2="""    function recusarDesafiosRecebidos(motivo){
      var ids=[];
      if(window._desafioMostrandoId)ids.push(window._desafioMostrandoId);
      (window._desafioFila||[]).forEach(function(it){ids.push(it.id);});
      window._desafioFila=[];window._desafioMostrando=false;window._desafioMostrandoId=null;
      var b=document.getElementById('desafio-banner');if(b)b.style.display='none';
      ids.forEach(function(id){db.collection('salas').doc(id).update({desafioRecusado:true,desafioMotivo:motivo}).catch(function(){});});
    }
    function exibirDesafio(){"""
B1="""      ok.onclick=function(){b.style.display='none';window._desafioMostrando=false;window._desafioMostrandoId=null;exibirDesafio();if(typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já está numa sala ou partida.');return;}if(typeof closeInspect=='function')closeInspect();if(typeof closeRanking=='function')closeRanking();entrarSala(item.id,currentUser,false,'');};"""
B2="""      ok.onclick=function(){b.style.display='none';window._desafioMostrando=false;window._desafioMostrandoId=null;if(typeof gameActive!='undefined'&&gameActive){db.collection('salas').doc(item.id).update({desafioRecusado:true,desafioMotivo:'em_partida'}).catch(function(){});exibirDesafio();return;}if(window._desafioPendenteId&&window._desafioPendenteId!==item.id){cancelarDesafioPendente(false);}else if(typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual&&salaAtual!==item.id){var _minhaSala=salaAtual;db.collection('salas').doc(_minhaSala).delete().catch(function(){});if(typeof limparOnline=='function')limparOnline();}if(typeof closeInspect=='function')closeInspect();if(typeof closeRanking=='function')closeRanking();entrarSala(item.id,currentUser,false,'');};"""
C1="""        var eu=(typeof currentUser!='undefined')?currentUser:null;
        if(eu===window._vigiaDesafioQuem)return;"""
C2="""        var eu=(typeof currentUser!='undefined')?currentUser:null;
        if(eu&&eu===window._vigiaDesafioQuem){if(window._desafioFila&&window._desafioFila.length&&!window._desafioMostrando&&!(typeof gameActive!='undefined'&&gameActive))exibirDesafio();return;}"""
D1="""    function prepararConfiguracao(vsIA) {
      cancelarDesafioPendente(true);"""
D2="""    function prepararConfiguracao(vsIA) {
      recusarDesafiosRecebidos('em_partida');
      cancelarDesafioPendente(true);"""
E1="""    function entrarSala(salald, nomeJogador, isCriador, senhaFornecida) {
      if (window._desafioPendenteId && window._desafioPendenteId !== salald) cancelarDesafioPendente(true);"""
E2="""    function entrarSala(salald, nomeJogador, isCriador, senhaFornecida) {
      recusarDesafiosRecebidos('em_partida');
      if (window._desafioPendenteId && window._desafioPendenteId !== salald) cancelarDesafioPendente(true);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function recusarDesafiosRecebidos(motivo){' in js:
    print('PATCH-83 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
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
print('PATCH-83 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
