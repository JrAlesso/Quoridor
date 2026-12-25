# PATCH-177: Sino imediato
# Aparece assim que loga, sem esperar conferencia.
# Mensagem nova confere a cada 5s. Exige o patch-176.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      setInterval(buscar,15000);setTimeout(buscar,2500);"""
A2="""      setInterval(function(){sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';if(window._posicionarSino)window._posicionarSino();},500);
      setInterval(buscar,5000);setTimeout(buscar,300);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'setInterval(buscar,5000)' in js:
    print('PATCH-177 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: o ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-177 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
