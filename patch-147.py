# PATCH-147: Medalha no card proprio + fechar tocando fora
# Card fixo mostra medalha se top 3. Confirmar remover
# fecha tocando fora ou Esc. Exige o patch-146.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""<span class="ranking-pos">'+pos+'º</span>'"""
A2="""<span class="ranking-pos">'+(pos===1?'🥇':pos===2?'🥈':pos===3?'🥉':pos+'º')+'</span>'"""
B1="""    function confirmarRemoverAmigo(id,nome){"""
B2="""    document.addEventListener('click',function(ev){if(ev.target&&ev.target.id==='amigos-confirmar-overlay')ev.target.classList.remove('show');});
    document.addEventListener('keydown',function(ev){if(ev.key==='Escape'){var ov=document.getElementById('amigos-confirmar-overlay');if(ov)ov.classList.remove('show');}});
    function confirmarRemoverAmigo(id,nome){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if "ev.target.id==='amigos-confirmar-overlay'" in js:
    print('PATCH-147 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-147 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
