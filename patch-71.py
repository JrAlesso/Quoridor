# PATCH-71: Classificacao - atualizacao em tempo real
# Com a tela aberta, a lista se atualiza sozinha quando algum
# jogador ganha/perde pontos, sem fechar e abrir. Ao fechar a
# tela, a escuta desliga. Quarta rodada, item 1. Exige patch-70.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""function openRanking(){"""
A2="""function ligarRankingTempoReal(){if(window.rankingTempoRealOff)return;try{var primeira=true;window.rankingTempoRealOff=db.collection('users').onSnapshot(function(){if(primeira){primeira=false;return;}var ov=document.getElementById('ranking-overlay');if(!ov||!ov.classList.contains('show'))return;clearTimeout(window.rankingTempoRealTimer);window.rankingTempoRealTimer=setTimeout(function(){var ov2=document.getElementById('ranking-overlay');if(ov2&&ov2.classList.contains('show'))renderRanking();},800);},function(){});}catch(e){window.rankingTempoRealOff=null;}}
    function desligarRankingTempoReal(){clearTimeout(window.rankingTempoRealTimer);if(window.rankingTempoRealOff){try{window.rankingTempoRealOff();}catch(e){}window.rankingTempoRealOff=null;}}
    function openRanking(){"""
B1="""document.getElementById('ranking-overlay').classList.add('show');renderRanking();}"""
B2="""document.getElementById('ranking-overlay').classList.add('show');renderRanking();ligarRankingTempoReal();}"""
C1="""function closeRanking(){document.getElementById('ranking-overlay').classList.remove('show');"""
C2="""function closeRanking(){desligarRankingTempoReal();document.getElementById('ranking-overlay').classList.remove('show');"""
D1="""sub.textContent='Top 100';"""
D2="""sub.textContent='Top 100 • ● ao vivo';"""
E1="""sub.textContent='Top 100 • '+t+(t===1?' jogador':' jogadores');"""
E2="""sub.textContent='Top 100 • '+t+(t===1?' jogador':' jogadores')+' • ● ao vivo';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js:
    print('PATCH-71 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',js.count(D1)),('E',js.count(E1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2).replace(D1,D2).replace(E1,E2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-71 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
