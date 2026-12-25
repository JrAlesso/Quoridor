# PATCH-179: Sino ao lado do nivel
# Card fixo no cabecalho, colado no nivel, menor.
# Exige o patch-178.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      sino.style.cssText='position:relative;width:32px;height:32px;border-radius:10px;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.95);font-size:15px;cursor:pointer;display:none';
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
A2="""      sino.style.cssText='position:relative;width:30px;height:30px;border-radius:9px;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.95);font-size:14px;cursor:pointer;display:none;flex:0 0 auto;margin-left:auto;margin-right:8px;align-self:center';
      (function(){
        var nivel=document.getElementById('user-level');
        if(nivel&&nivel.parentNode)nivel.parentNode.insertBefore(sino,nivel);
        else document.body.appendChild(sino);
      })();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'margin-left:auto;margin-right:8px' in js:
    print('PATCH-179 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-179 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
