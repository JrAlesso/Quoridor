# PATCH-56: Classificacao - efeito da skin animado no podio
# As skins do podio passam a animar o efeito (fogo, gelo, etc.),
# redesenhando enquanto a Classificacao estiver aberta. Fecha a
# tela ou entra na busca, a animacao para sozinha. A lista continua
# parada pra nao pesar no celular. Exige o patch-55.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""+'</div>';c.style.display='block';pintarSkinsRanking(c);}"""
A2="""+'</div>';c.style.display='block';pintarSkinsRanking(c);animarSkinsPodio();}"""
B1="""function renderRankingPodio(r){"""
B2="""function animarSkinsPodio(){if(window.rankingPodioAnim)cancelAnimationFrame(window.rankingPodioAnim);function passo(){var ov=document.getElementById('ranking-overlay');var c=document.getElementById('ranking-podio');if(!ov||!ov.classList.contains('show')||!c||c.style.display=='none'){window.rankingPodioAnim=null;return;}pintarSkinsRanking(c);window.rankingPodioAnim=requestAnimationFrame(passo);}window.rankingPodioAnim=requestAnimationFrame(passo);}
    function renderRankingPodio(r){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js:
    print('PATCH-56 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-56 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
