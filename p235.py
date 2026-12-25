# PATCH-235: Moeda skins + Noel em pe
# Vitoria online +150, derrota +40.
# Exige patches 230 e 233.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="return {games: s.games, wins: s.wins,"
A2="return {points: s.points || 0, games: s.games, wins: s.wins,"
B1="return {games:0,wins:0,losses:0,"
B2="return {points:0,games:0,wins:0,losses:0,"
C1="""      userStats.games = stats.games;"""
C2="""      userStats.points = stats.points || 0;
      userStats.games = stats.games;"""
D1="""                stats.xp = (stats.xp || 0) + _xpGanho;"""
D2="""                stats.xp = (stats.xp || 0) + _xpGanho;
                stats.points = (stats.points || 0) + (_euVenci ? 150 : 40);"""
E1="""    if (p === 1) { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }
    if (active) {"""
E2="""    if (p === 1 && skin.categoria !== 'eventos') { ctx.translate(x, y); ctx.rotate(Math.PI); ctx.translate(-x, -y); }
    if (active) {"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_euVenci ? 150 : 40' in js:
    print('PATCH-235 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
for n,a,b in pares:print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-235 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
