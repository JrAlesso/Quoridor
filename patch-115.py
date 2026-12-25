# PATCH-115: Quinta rodada 3 - percentil no card
# Embaixo do "faltam X ELO" aparece "Entre os X% melhores"
# pra quem esta na metade de cima da Classificacao.
# Exige o patch-114.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
CSS=os.path.join(R,'public','style.css')
A1="""</span><span class="ranking-progresso">"""
A2="""</span>'+(lista.length>1&&pos<=Math.ceil(lista.length/2)?'<span class="ranking-percentil">📊 Entre os '+Math.ceil(pos/lista.length*100)+'% melhores • '+lista.length+' jogadores</span>':'')+'<span class="ranking-progresso">"""
B1="""    .ranking-faltam{color:#ffd700;font-size:12px;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}"""
B2="""    .ranking-faltam{color:#ffd700;font-size:12px;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ranking-percentil{color:#b8a99a;font-size:12px;font-weight:700}"""
try:
    js=open(JS,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'ranking-percentil' in js:
    print('PATCH-115 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'js'),('B',B1,B2,'css')]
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
print('PATCH-115 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
