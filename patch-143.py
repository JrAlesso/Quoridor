# PATCH-143: Bloqueio blindado
# Bloqueado nao apaga o bloqueio tocando Bloquear de volta,
# e desafio de bloqueado e recusado sem mostrar o aviso.
# Exige o patch-142.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""if(a&&a.status==='bloqueada'&&a.de===meuUid){ref.delete()"""
A2="""if(a&&a.status==='bloqueada'&&a.de!==meuUid){avisoDesafio('Este jogador te bloqueou.');return;}if(a&&a.status==='bloqueada'&&a.de===meuUid){ref.delete()"""
B1="""window._desafioFila.push({id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0,rodadas:dt.rodadas||1,tempo:dt.tempo||30,chegouEm:Date.now()});window._desafioFila.sort(function(a,b){return (a.chegouEm||0)-(b.chegouEm||0);});exibirDesafio();});"""
B2="""var _item={id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0,rodadas:dt.rodadas||1,tempo:dt.tempo||30,chegouEm:Date.now()};var _uidQ=uidDoJogador(dt.jogador1),_meuQ=meuUidAmigos();function _mostrar(){window._desafioFila.push(_item);window._desafioFila.sort(function(a,b){return (a.chegouEm||0)-(b.chegouEm||0);});exibirDesafio();}if(_uidQ&&_meuQ){db.collection('amizades').doc(amizadeId(_meuQ,_uidQ)).get().then(function(_ad){if(_ad.exists&&(_ad.data()||{}).status==='bloqueada'){recusarDesafioSeguro(d.id,'bloqueado');return;}_mostrar();}).catch(function(){_mostrar();});}else _mostrar();});"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Este jogador te bloqueou.' in js:
    print('PATCH-143 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-143 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
