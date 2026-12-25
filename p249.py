# PATCH-249: cliente nunca apaga sala que comecou
# As regras ja recusam delete em_andamento; o cliente ainda
# tentava em 4 pontos (limpeza de sala velha ao desafiar/criar,
# aceitar desafio com sala propria aberta, sair pelo lobby na
# corrida do oponente entrando). Agora: so apaga esperando;
# no lobby, se o oponente entrou na corrida, finaliza com ele
# vencedor (desistir) em vez de apagar a partida comecada.
# Ordem: aplicar/publicar ANTES das regras fase7 (fase6 aceita
# cliente novo; fase7 mantem delete nunca em_andamento).
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""if(dt.desafioPara&&(dt.desafioRecusado||(dt.desafioExpiraEm&&dt.desafioExpiraEm<=Date.now()))){db.collection('salas').doc(d.id).delete().catch(function(){});return;}var vivo=(Date.now()-(dt.lastSeen1||0)<300000)||(dt.status==='em_andamento'&&Date.now()-(dt.lastSeen2||0)<30000);if(vivo)jaTem=true;else db.collection('salas').doc(d.id).delete().catch(function(){});"""
A2="""if(dt.desafioPara&&(dt.desafioRecusado||(dt.desafioExpiraEm&&dt.desafioExpiraEm<=Date.now()))){if(dt.status==='esperando')db.collection('salas').doc(d.id).delete().catch(function(){});return;}var vivo=(Date.now()-(dt.lastSeen1||0)<300000)||(dt.status==='em_andamento'&&Date.now()-(dt.lastSeen2||0)<30000);if(vivo)jaTem=true;else if(dt.status==='esperando')db.collection('salas').doc(d.id).delete().catch(function(){});"""
B1="""var _minhaSala=salaAtual;db.collection('salas').doc(_minhaSala).delete().catch(function(){});"""
B2="""var _minhaSala=salaAtual;var _refMinha249=db.collection('salas').doc(_minhaSala);db.runTransaction(function(tx){return tx.get(_refMinha249).then(function(d){if(d.exists&&d.data().status==='esperando')tx.delete(_refMinha249);});}).catch(function(){});"""
C1="""            else { db.collection('salas').doc(_d.id).delete().catch(function(){}); }"""
C2="""            else if (_st === 'esperando') { db.collection('salas').doc(_d.id).delete().catch(function(){}); }"""
D1="""          // Ainda esperando oponente: apaga a sala, nao ha vencedor.
          db.collection('salas').doc(_salaSair).delete().catch(function(){});"""
D2="""          // Ainda esperando oponente: apaga a sala, nao ha vencedor.
          // PATCH-249: se o oponente entrou na corrida, a sala ja
          // comecou: finaliza com ele vencedor, nunca apaga.
          var _refSair249 = db.collection('salas').doc(_salaSair);
          db.runTransaction(function(tx){return tx.get(_refSair249).then(function(d){if(!d.exists)return;var _dd=d.data()||{};if(_dd.status==='esperando')tx.delete(_refSair249);else if(_dd.status==='em_andamento'&&_dd.jogador2)tx.update(_refSair249,{status:'finalizada',vencedor:_dd.jogador2});});}).catch(function(){});"""
js=open(JS,encoding='utf-8').read()
if '_refMinha249' in js:
    print('PATCH-249 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
for n,a,b in pares: print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares: js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-249 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
