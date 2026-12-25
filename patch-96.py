# PATCH-96: Recusar desafio nao marca sala ja aceita
# Outro lado da corrida do patch-95: recusar (botao, sair, entrar
# em outra partida ou recusa automatica) marcava a sala como
# recusada sem conferir o estado; se o desafio tinha acabado de
# ser aceito, a sala da partida era marcada e apagada. Agora
# recusar so vale em sala ainda esperando, e o lado de quem
# desafiou ignora recusa em sala que ja esta em partida.
# Exige o patch-95.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function recusarDesafiosRecebidos(motivo){"""
A2="""    function recusarDesafioSeguro(id,motivo){
      var ref=db.collection('salas').doc(id);
      var dados={desafioRecusado:true};
      if(motivo)dados.desafioMotivo=motivo;
      db.runTransaction(function(tx){return tx.get(ref).then(function(d){if(d.exists&&d.data().status==='esperando'&&!d.data().desafioRecusado)tx.update(ref,dados);});}).catch(function(){});
    }
    function recusarDesafiosRecebidos(motivo){"""
B1="""      ids.forEach(function(id){db.collection('salas').doc(id).update({desafioRecusado:true,desafioMotivo:motivo}).catch(function(){});});"""
B2="""      ids.forEach(function(id){recusarDesafioSeguro(id,motivo);});"""
C1="""db.collection('salas').doc(item.id).update({desafioRecusado:true,desafioMotivo:'em_partida'}).catch(function(){});exibirDesafio();return;}"""
C2="""recusarDesafioSeguro(item.id,'em_partida');exibirDesafio();return;}"""
D1="""db.collection('salas').doc(item.id).update({desafioRecusado:true}).catch(function(){});exibirDesafio();};"""
D2="""recusarDesafioSeguro(item.id);exibirDesafio();};"""
E1="""db.collection('salas').doc(d.id).update({desafioRecusado:true,desafioMotivo:'em_partida'}).catch(function(){});return;}"""
E2="""recusarDesafioSeguro(d.id,'em_partida');return;}"""
F1="""          } else if (data.desafioRecusado) {"""
F2="""          } else if (data.desafioRecusado && data.status === 'esperando') {"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function recusarDesafioSeguro(id,motivo){' in js:
    print('PATCH-96 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2)]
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
print('PATCH-96 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
