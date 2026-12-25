# PATCH-227: Titulo do 3o lugar
# Terceiro recebe o titulo unico da temporada.
# Exige o patch-226.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          var a=d.exists?(d.data()||{}):{};
          var total=(a.torcida1||[]).length+(a.torcida2||[]).length+(a.plateia||[]).length;"""
A2="""          var a=d.exists?(d.data()||{}):{};
          var total=(a.torcida1||[]).length+(a.torcida2||[]).length+(a.plateia||[]).length;
          if(a.terceiro&&a.terceiro===currentUser&&a.tituloTerceiro){
          var _st3=getStats();
          if(_st3.tituloArena!==a.tituloTerceiro){
            _st3.tituloArena=a.tituloTerceiro;
            _st3.equippedTitle=a.tituloTerceiro;
            if(typeof saveStats==='function')saveStats(_st3);
            window.avisoJogo('🥉 Tu ficaste em 3º na temporada! Título recebido: '+a.tituloTerceiro);
          }
        }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_st3.tituloArena' in js:
    print('PATCH-227 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-227 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
