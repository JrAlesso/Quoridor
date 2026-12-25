# PATCH-202: Iniciar final da Arena
# Finalista desafia o outro finalista direto da Arena.
# Exige o patch-201.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        corpo.querySelectorAll('[data-torcer]').forEach(function(btn){"""
A2="""        var souFinalista=typeof currentUser!=='undefined'&&currentUser&&f1&&f2&&(currentUser===f1.n||currentUser===f2.n);
        if(souFinalista){
          var oponente=currentUser===f1.n?f2.n:f1.n;
          var btnFinal=document.createElement('button');
          btnFinal.textContent='⚔️ Iniciar final contra '+oponente;
          btnFinal.style.cssText='width:100%;margin-top:16px;background:#ffd700;border:none;color:#1a1410;border-radius:12px;padding:14px;font-weight:bold;font-size:15px;cursor:pointer';
          btnFinal.onclick=function(){
            document.getElementById('arena-overlay').style.display='none';
            desafiarJogador(oponente);
          };
          corpo.appendChild(btnFinal);
        }
        corpo.querySelectorAll('[data-torcer]').forEach(function(btn){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Iniciar final contra' in js:
    print('PATCH-202 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-202 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
