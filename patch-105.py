# PATCH-105: Decisoes da auditoria I7+C8
# Aba Aproveitamento: quem tem menos de 10 partidas fica depois
# de quem tem 10 ou mais (1 vitoria em 1 partida nao passa na
# frente de 99 em 100). Conquista 💎 passa a ser ao chegar no
# Diamante (625 ELO), nao no Mestre (1125). Exige o patch-104.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""pc:numSeguro(t.games)?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):0});"""
A2="""pc:numSeguro(t.games)?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):0,pcm:numSeguro(t.games)>=10?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):-1});"""
B1="""window.rankingOrdem=='aproveitamento'?'pc':'e'"""
B2="""window.rankingOrdem=='aproveitamento'?'pcm':'e'"""
C1="""if(mr>=1125)b.push('💎');"""
C2="""if(mr>=625)b.push('💎');"""
D1="""💎1125 🏆23225 ELO"""
D2="""💎625 🏆23225 ELO"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'pcm:' in js:
    print('PATCH-105 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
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
print('PATCH-105 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
