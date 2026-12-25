# PATCH-55: Classificacao - skin equipada no avatar
# O circulo do avatar (lista, podio e card fixo) mostra a skin
# equipada do jogador, desenhada igual a loja, em vez da letra do
# nome. Skin de pais mostra a bandeira. Sem skin valida, volta a
# letra. So visual; dados e ordem nao mudam. Exige o patch-54.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""v:t.wins||0,nv:t.level||1,j:t.games||0"""
A2="""v:t.wins||0,nv:t.level||1,j:t.games||0,sk:t.equippedSkin||'classic'"""
B1="""<span class="ranking-avatar">'+p.n.charAt(0).toUpperCase()+'</span>"""
B2="""'+rankingAvatarHtml(p.n,p.sk,'ranking-avatar')+'"""
C1="""<div class="podio-avatar'+(eu?' podio-eu':'')+'">'+p.n.charAt(0).toUpperCase()+'</div>"""
C2="""'+rankingAvatarHtml(p.n,p.sk,'podio-avatar'+(eu?' podio-eu':''))+'"""
D1="""<span class="ranking-avatar">'+currentUser.charAt(0).toUpperCase()+'</span>"""
D2="""'+rankingAvatarHtml(currentUser,s.equippedSkin||'classic','ranking-avatar')+'"""
E1="""function renderRankingPodio(r){"""
E2="""function rankingAvatarHtml(nome,skinId,classe){var skin=null;if(typeof SKINS!='undefined'){for(var i=0;i<SKINS.length;i++){if(SKINS[i].id===skinId){skin=SKINS[i];break;}}}if(!skin)return '<span class="'+classe+'">'+nome.charAt(0).toUpperCase()+'</span>';if(skin.emoji)return '<span class="'+classe+' ranking-avatar-emoji" title="'+skin.nome+'">'+skin.emoji+'</span>';return '<span class="'+classe+' ranking-avatar-skin" title="'+skin.nome+'"><canvas class="ranking-skin-canvas" data-skin="'+skin.id+'"></canvas></span>';}
    function pintarSkinsRanking(raiz){if(!raiz||typeof SKINS=='undefined'||typeof drawSkinPreview!='function')return;var cs=raiz.querySelectorAll('.ranking-skin-canvas');for(var i=0;i<cs.length;i++){var id=cs[i].getAttribute('data-skin');for(var k=0;k<SKINS.length;k++){if(SKINS[k].id===id){drawSkinPreview(cs[i],SKINS[k]);break;}}}}
    function renderRankingPodio(r){"""
F1="""l.innerHTML=h;renderRankingEu();"""
F2="""l.innerHTML=h;pintarSkinsRanking(l);renderRankingEu();"""
G1="""+'</div>';c.style.display='block';}"""
G2="""+'</div>';c.style.display='block';pintarSkinsRanking(c);}"""
H1="""c.style.display='block';}).catch(function(){c.style.display='none';});}"""
H2="""c.style.display='block';pintarSkinsRanking(c);}).catch(function(){c.style.display='none';});}"""
I1="""    .podio-3 .podio-bloco{height:28px;background:linear-gradient(180deg,#e09a52,#a05a24)}"""
I2=I1+"""
    .ranking-avatar-skin,.podio-avatar.ranking-avatar-skin{background:rgba(255,215,140,0.10);overflow:hidden}
    .ranking-skin-canvas{width:34px;height:34px;display:block}
    .podio-avatar .ranking-skin-canvas{width:42px;height:42px}
    .podio-1 .ranking-skin-canvas{width:52px;height:52px}
    .ranking-avatar-emoji{font-size:20px;background:rgba(255,215,140,0.10)}
    .podio-avatar.ranking-avatar-emoji{font-size:24px}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in js and E2 in js and F2 in js and G2 in js and H2 in js and I2 in cs:
    print('PATCH-55 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',js.count(D1)),('E',js.count(E1)),('F',js.count(F1)),('G',js.count(G1)),('H',js.count(H1)),('I',cs.count(I1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2).replace(D1,D2).replace(E1,E2).replace(F1,F2).replace(G1,G2).replace(H1,H2);cs=cs.replace(I1,I2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-55 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
