# PATCH-188: Amigos limpeza
# Remove codigo morto do sino. Exige o patch-187.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'var pedidos=[],amigos=[];' not in js:
    print('PATCH-188 ja aplicado. Nada foi alterado.');sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace("var pedidos=[],amigos=[];","var amigos=[];")
js=js.replace("if(a.status==='pendente'&&a.para===meuUid)pedidos.push(a);","")
js=js.replace("window._notifs=window._notifs.filter(function(n){return n.tipo==='pedido';});","window._notifs=[];")
js=js.replace("      window._desenharSino=desenharSino;\n","")
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-188 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
