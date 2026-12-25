# PATCH-176: Card do sino sem mover nada
# Nivel fica exatamente onde estava. So adiciona o card
# do sino ao lado, posicionado sem empurrar layout.
# Exige o patch-175.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      sino.style.cssText='position:relative;width:38px;height:38px;border-radius:50%;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.92);font-size:17px;cursor:pointer;display:none;vertical-align:middle;margin-left:8px';
      (function(){var nivel=document.getElementById('user-level');if(nivel&&nivel.parentNode){nivel.parentNode.insertBefore(sino,nivel.nextSibling);}else document.body.appendChild(sino);})();"""
A2="""      sino.style.cssText='position:fixed;z-index:9998;width:40px;height:40px;border-radius:12px;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.95);font-size:18px;cursor:pointer;display:none;box-shadow:0 4px 14px rgba(0,0,0,0.45)';
      document.body.appendChild(sino);
      function posicionarSino(){var nivel=document.getElementById('user-level');if(!nivel)return;var r=nivel.getBoundingClientRect();sino.style.left=Math.max(8,r.left-50)+'px';sino.style.top=(r.top+(r.height/2)-20)+'px';}
      window._posicionarSino=posicionarSino;
      window.addEventListener('resize',posicionarSino);"""
B1="""        sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'inline-block':'none';"""
B2="""        sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';
        if(window._posicionarSino)window._posicionarSino();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_posicionarSino' in js:
    print('PATCH-176 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-176 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
