# PATCH-164: Estatisticas dos dois jogadores
# Paredes/jogadas contam pro meu indice online, nao so
# pro jogador 1. Exige o patch-163.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      if (G.turn === 0) seriesStats.userMoves++;"""
A2="""      if (G.turn === (G.online && typeof G.meuIndice === 'number' ? G.meuIndice : 0)) seriesStats.userMoves++;"""
B1="""      if (G.turn === 0) seriesStats.userWalls++;"""
B2="""      if (G.turn === (G.online && typeof G.meuIndice === 'number' ? G.meuIndice : 0)) seriesStats.userWalls++;"""
C1="""        if (h.turn === 0) seriesStats.userWalls--;"""
C2="""        if (h.turn === (G.online && typeof G.meuIndice === 'number' ? G.meuIndice : 0)) seriesStats.userWalls--;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'seriesStats.userMoves++;' in js and 'meuIndice : 0)) seriesStats.userMoves' in js:
    print('PATCH-164 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
ck=[(n,js.count(a)) for n,a,b in pares]
for n,c in ck:print(n+':',c)
if not all(c>=1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-164 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
