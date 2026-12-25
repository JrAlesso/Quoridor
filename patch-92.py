# PATCH-92: Correcao da auditoria I1 - seta de posicao consumida
# A posicao era gravada a cada atualizacao da tela, entao abrir e
# fechar rapido consumia a seta sem ser vista, e mudar de posicao
# com a tela aberta nao aparecia na proxima abertura. Agora a
# posicao so e gravada ao fechar a Classificacao, comparando
# sempre com a ultima vez que ela foi fechada.
# Exige o patch-91.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function openRanking(){try{window.rankingPosAnterior="""
A2="""    function openRanking(){window._rankingMinhaPos=null;try{window.rankingPosAnterior="""
B1="""    function closeRanking(){clearTimeout(window.rankingBuscaTimer);desligarRankingTempoReal();"""
B2="""    function closeRanking(){clearTimeout(window.rankingBuscaTimer);desligarRankingTempoReal();try{if(window._rankingMinhaPos&&typeof currentUser!='undefined'&&currentUser)localStorage.setItem('quoridor_ranking_pos_'+currentUser,String(window._rankingMinhaPos));}catch(e){}"""
C1="""try{localStorage.setItem('quoridor_ranking_pos_'+currentUser,String(pos));}catch(e){}"""
C2="""window._rankingMinhaPos=pos;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_rankingMinhaPos' in js:
    print('PATCH-92 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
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
print('PATCH-92 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
