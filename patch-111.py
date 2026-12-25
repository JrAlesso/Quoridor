# PATCH-111: Bolinha vermelha pra quem esta offline
# Verde online, vermelha offline, na lista e no podio.
# Exige o patch-110.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
CSS=os.path.join(R,'public','style.css')
A1="""<span class="ranking-nome">'+(rankingOnline(p)?'<span class="ranking-online-dot"></span>':'')+escHtml(p.n)"""
A2="""<span class="ranking-nome"><span class="ranking-online-dot'+(rankingOnline(p)?'':' ranking-offline-dot')+'"></span>'+escHtml(p.n)"""
B1="""<div class="podio-nome">'+(rankingOnline(p)?'<span class="ranking-online-dot"></span>':'')+escHtml(p.n)"""
B2="""<div class="podio-nome"><span class="ranking-online-dot'+(rankingOnline(p)?'':' ranking-offline-dot')+'"></span>'+escHtml(p.n)"""
C1="""    .ranking-online-dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#2ecc71;box-shadow:0 0 6px #2ecc71;margin-right:6px;vertical-align:middle}"""
C2="""    .ranking-online-dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#2ecc71;box-shadow:0 0 6px #2ecc71;margin-right:6px;vertical-align:middle}
    .ranking-offline-dot{background:#e74c3c;box-shadow:0 0 6px rgba(231,76,60,0.7)}"""
try:
    js=open(JS,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'ranking-offline-dot' in js:
    print('PATCH-111 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'js'),('B',B1,B2,'js'),('C',C1,C2,'css')]
ck=[(n,(js if t=='js' else css).count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
shutil.copy2(CSS,CSS+'.bak_'+ts);print('Backup:',CSS+'.bak_'+ts)
for n,a,b,t in pares:
    if t=='js':js=js.replace(a,b)
    else:css=css.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
open(CSS,'w',encoding='utf-8').write(css)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    shutil.copy2(CSS+'.bak_'+ts,CSS)
    sys.exit(1)
print('PATCH-111 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
