# PATCH-178: Sino card fixo de verdade
# No fluxo da tela, menor, sem flutuar, sem sobrepor,
# sem pular de canto. Exige o patch-177.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      sino.style.cssText='position:fixed;z-index:9998;width:40px;height:40px;border-radius:12px;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.95);font-size:18px;cursor:pointer;display:none;box-shadow:0 4px 14px rgba(0,0,0,0.45)';
      document.body.appendChild(sino);
      function posicionarSino(){var nivel=document.getElementById('user-level');if(!nivel)return;var r=nivel.getBoundingClientRect();sino.style.left=Math.max(8,r.left-50)+'px';sino.style.top=(r.top+(r.height/2)-20)+'px';}
      window._posicionarSino=posicionarSino;
      window.addEventListener('resize',posicionarSino);"""
A2="""      sino.style.cssText='position:relative;width:32px;height:32px;border-radius:10px;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.95);font-size:15px;cursor:pointer;display:none';
      (function(){
        var nivel=document.getElementById('user-level');
        var header=nivel?nivel.parentNode:null;
        var linha=document.createElement('div');
        linha.id='sino-linha';
        linha.style.cssText='display:flex;justify-content:flex-end;padding:6px 14px 0';
        linha.appendChild(sino);
        if(header&&header.parentNode)header.parentNode.insertBefore(linha,header.nextSibling);
        else document.body.appendChild(linha);
      })();"""
B1="""      setInterval(function(){sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';if(window._posicionarSino)window._posicionarSino();},500);"""
B2="""      setInterval(function(){sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';},300);"""
C1="""        sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';
        if(window._posicionarSino)window._posicionarSino();"""
C2="""        sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'sino-linha' in js:
    print('PATCH-178 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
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
print('PATCH-178 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
