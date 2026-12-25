# PATCH-90: Correcao da auditoria Q3 - Classificacao le tudo 3x
# Cada abertura/aba/busca/tempo real lia a colecao de jogadores
# inteira 2 vezes mais a consulta do card, e o tempo real jogava
# fora o que ja tinha recebido. Agora a lista e lida uma vez, o
# tempo real atualiza essa mesma lista e o card da propria
# posicao sai dela, sem consulta extra e sem divergir da lista.
# De quebra, podio/card velhos nao ficam na tela ao reabrir e o
# selo "ao vivo" some se a conexao cair. Exige o patch-89.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function ligarRankingTempoReal(){if(window.rankingTempoRealOff)return;try{var primeira=true;window.rankingTempoRealOff=db.collection('users').onSnapshot(function(){if(primeira){primeira=false;return;}"""
A2="""    function ligarRankingTempoReal(){if(window.rankingTempoRealOff)return;try{var primeira=true;window.rankingTempoRealOff=db.collection('users').onSnapshot(function(snap){window._rankingJogadores=coletarJogadoresRanking(snap);if(primeira){primeira=false;return;}"""
B1="""},function(){});}catch(e){window.rankingTempoRealOff=null;}}"""
B2="""},function(){window.rankingTempoRealOff=null;var sub=document.getElementById('ranking-subtitulo');if(sub)sub.textContent=sub.textContent.replace(' • ● ao vivo','');});}catch(e){window.rankingTempoRealOff=null;}}"""
C1="""var l=document.getElementById('ranking-list');if(l)l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Carregando...</div>';document.getElementById('ranking-overlay').classList.add('show');renderRanking();ligarRankingTempoReal();}"""
C2="""var l=document.getElementById('ranking-list');if(l)l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Carregando...</div>';var pd=document.getElementById('ranking-podio');if(pd)pd.style.display='none';var ec=document.getElementById('ranking-eu-card');if(ec)ec.style.display='none';document.getElementById('ranking-overlay').classList.add('show');renderRanking();ligarRankingTempoReal();}"""
D1="""    function renderRanking(){var l=document.getElementById('ranking-list');if(!l)return;var sub=document.getElementById('ranking-subtitulo');if(sub)sub.textContent='Top 100 • ● ao vivo';try{db.collection('users').get().then(function(c){var t=c.size;if(sub)sub.textContent='Top 100 • '+t+(t===1?' jogador':' jogadores')+' • ● ao vivo';}).catch(function(){});}catch(e){}db.collection('users').get().then(function(s){var r=[];s.forEach(function(d){var a=d.data()||{},t=a.stats||{};r.push({n:String(a.username||d.id),e:numSeguro(t.rankPoints),v:numSeguro(t.wins),nv:numSeguro(t.level)||1,j:numSeguro(t.games),sk:String(t.equippedSkin||'classic'),tt:String(t.equippedTitle||'Recruta'),st:numSeguro(t.streak),pc:numSeguro(t.games)?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):0});});var campo="""
D2="""    function coletarJogadoresRanking(s){var r=[];s.forEach(function(d){var a=d.data()||{},t=a.stats||{};r.push({n:String(a.username||d.id),e:numSeguro(t.rankPoints),v:numSeguro(t.wins),nv:numSeguro(t.level)||1,j:numSeguro(t.games),sk:String(t.equippedSkin||'classic'),tt:String(t.equippedTitle||'Recruta'),st:numSeguro(t.streak),pc:numSeguro(t.games)?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):0});});return r;}
    function renderRanking(){var l=document.getElementById('ranking-list');if(!l)return;var sub=document.getElementById('ranking-subtitulo');function desenhar(r){if(sub)sub.textContent='Top 100 • '+r.length+(r.length===1?' jogador':' jogadores')+(window.rankingTempoRealOff?' • ● ao vivo':'');var campo="""
E1="""l.innerHTML=h;pintarSkinsRanking(l);renderRankingEu();}).catch(function(){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Não foi possível carregar a classificação.</div>';});}"""
E2="""l.innerHTML=h;pintarSkinsRanking(l);renderRankingEu();}if(window._rankingJogadores){desenhar(window._rankingJogadores.slice());return;}db.collection('users').get().then(function(s){if(!window._rankingJogadores)window._rankingJogadores=coletarJogadoresRanking(s);desenhar(window._rankingJogadores.slice());}).catch(function(){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Não foi possível carregar a classificação.</div>';var pd=document.getElementById('ranking-podio');if(pd)pd.style.display='none';});}"""
F1="""var s=typeof getStats=='function'?getStats():{};var elo=typeof s.rankPoints=='number'?s.rankPoints:0;db.collection('users').where('stats.rankPoints','>',elo).get().then(function(q){var pos=q.size+1;"""
F2="""var s=typeof getStats=='function'?getStats():{};var lista=window._rankingJogadores||[];var meu=null;for(var mi=0;mi<lista.length;mi++){if(lista[mi].n.toLowerCase()===currentUser.toLowerCase()){meu=lista[mi];break;}}if(meu)s={rankPoints:meu.e,wins:meu.v,games:meu.j,level:meu.nv,streak:meu.st,equippedSkin:meu.sk,equippedTitle:meu.tt};var elo=numSeguro(s.rankPoints);var pos=1;for(var pi2=0;pi2<lista.length;pi2++){if(lista[pi2].e>elo)pos++;}"""
G1="""var acima=null;q.forEach(function(d){var st=(d.data()||{}).stats||{};var e=typeof st.rankPoints=='number'?st.rankPoints:null;if(e!==null&&e>elo&&(acima===null||e<acima))acima=e;});"""
G2="""var acima=null;for(var ai=0;ai<lista.length;ai++){if(lista[ai].e>elo&&(acima===null||lista[ai].e<acima))acima=lista[ai].e;}"""
H1="""c.style.display='block';pintarSkinsRanking(c);}).catch(function(){c.style.display='none';});}"""
H2="""c.style.display='block';pintarSkinsRanking(c);}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function coletarJogadoresRanking(s){' in js:
    print('PATCH-90 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2),('G',G1,G2),('H',H1,H2)]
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
print('PATCH-90 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
