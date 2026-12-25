# PATCH-110: Aba Nivel vira Sequencias
# Nivel e progresso permanente da conta e nao combina com
# ranking de temporada que reinicia. A aba passa a ordenar
# pela sequencia atual de vitorias. Exige o patch-109.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
A1="""<button class="ranking-aba" data-ordem="nivel">Nível</button>"""
A2="""<button class="ranking-aba" data-ordem="sequencia">Sequências</button>"""
B1="""window.rankingOrdem=='nivel'?'nv'"""
B2="""window.rankingOrdem=='sequencia'?'st'"""
C1="""ordem=='nivel'?'Nv '+p.nv"""
C2="""ordem=='sequencia'?'🔥'+p.st"""
D1="""window.rankingOrdem=='nivel'?p.nv+'<span class="ranking-elo-label"> Nv</span>'"""
D2="""window.rankingOrdem=='sequencia'?p.st+'<span class="ranking-elo-label"> 🔥</span>'"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'data-ordem="sequencia"' in html:
    print('PATCH-110 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'js'),('C',C1,C2,'js'),('D',D1,D2,'js')]
ck=[(n,(js if t=='js' else html).count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
shutil.copy2(HTML,HTML+'.bak_'+ts);print('Backup:',HTML+'.bak_'+ts)
for n,a,b,t in pares:
    if t=='js':js=js.replace(a,b)
    else:html=html.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
open(HTML,'w',encoding='utf-8').write(html)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    shutil.copy2(HTML+'.bak_'+ts,HTML)
    sys.exit(1)
print('PATCH-110 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
