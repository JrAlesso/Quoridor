# PATCH-51: Classificacao - aproveitamento e partidas
# A linha de cada jogador e o card fixo passam a mostrar vitorias/
# partidas e o aproveitamento: "8V/12 - 67%". Exige o patch-50.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""v:t.wins||0,nv:t.level||1"""
A2="""v:t.wins||0,nv:t.level||1,j:t.games||0"""
B1="""+p.v+'V • Nv '+p.nv"""
B2="""+p.v+'V/'+p.j+' • '+(p.j?Math.round(p.v/p.j*100):0)+'% • Nv '+p.nv"""
C1="""+(s.wins||0)+'V • Nv '+(s.level||1)"""
C2="""+(s.wins||0)+'V/'+(s.games||0)+' • '+(s.games?Math.round((s.wins||0)/s.games*100):0)+'% • Nv '+(s.level||1)"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js:
    print('PATCH-51 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-51 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
