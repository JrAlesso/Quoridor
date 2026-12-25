# PATCH-109: Abas ordenam de verdade
# A aba Aproveitamento tinha minimo de 10 partidas (patch-105);
# como ninguem tinha 10, todos empatavam e a ordem caia pro
# ELO, parecendo que a aba nao fazia nada. Agora aproveitamento
# ordena pelo percentual direto, e o numero grande da direita
# mostra o valor da aba escolhida (V, Nv, % ou ELO).
# Exige o patch-108.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""window.rankingOrdem=='aproveitamento'?'pcm':'e'"""
A2="""window.rankingOrdem=='aproveitamento'?'pc':'e'"""
B1="""<span class="ranking-elo">'+p.e+'<span class="ranking-elo-label"> ELO</span></span>"""
B2="""<span class="ranking-elo">'+(window.rankingOrdem=='vitorias'?p.v+'<span class="ranking-elo-label"> V</span>':window.rankingOrdem=='nivel'?p.nv+'<span class="ranking-elo-label"> Nv</span>':window.rankingOrdem=='aproveitamento'?Math.round(p.pc*100)+'<span class="ranking-elo-label">%</span>':p.e+'<span class="ranking-elo-label"> ELO</span>')+'</span>"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and 'ranking-elo-label"> V</span>' in js:
    print('PATCH-109 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-109 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
