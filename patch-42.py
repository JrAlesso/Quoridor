# PATCH-42 compacto: Classificacao top 100 por ELO (mesmo resultado do patch-42)
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');HT=os.path.join(R,'public','index.html');CS=os.path.join(R,'public','style.css')
A1="    document.getElementById('btn-ranking').addEventListener('click', function(){ alert('Classificação em breve!'); });"
A2="    document.getElementById('btn-ranking').addEventListener('click', openRanking);"
B1="""    function closeTitles() {
      document.getElementById('titles-overlay').classList.remove('show');
      document.getElementById('title-search').value = '';
      titleSearchQuery = '';
    }"""
B2=B1+"""

    function openRanking(){var l=document.getElementById('ranking-list');if(l)l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Carregando...</div>';document.getElementById('ranking-overlay').classList.add('show');renderRanking();}
    function closeRanking(){document.getElementById('ranking-overlay').classList.remove('show');}
    function renderRanking(){var l=document.getElementById('ranking-list');if(!l)return;db.collection('users').orderBy('stats.rankPoints','desc').limit(100).get().then(function(s){var r=[];s.forEach(function(d){var a=d.data()||{},t=a.stats||{};r.push({n:a.username||d.id,e:typeof t.rankPoints=='number'?t.rankPoints:0,v:t.wins||0,nv:t.level||1});});r.sort(function(a,b){return b.e-a.e;});r=r.slice(0,100);if(!r.length){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Nenhum jogador ainda.</div>';return;}var h='';for(var i=0;i<r.length;i++){var p=r[i],pat=typeof obterPatente=='function'?obterPatente(p.e).nomeCompleto:'',eu=typeof currentUser!='undefined'&&currentUser&&p.n===currentUser;h+='<div class="ranking-row'+(eu?' ranking-eu':'')+'"><span class="ranking-pos">'+(i+1)+'º</span><span class="ranking-nome">'+p.n+(eu?' (você)':'')+'</span><span class="ranking-pat">'+pat+'</span><span class="ranking-elo">'+p.e+' ELO</span><span class="ranking-det">'+p.v+'V • Nv '+p.nv+'</span></div>';}l.innerHTML=h;}).catch(function(){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Não foi possível carregar a classificação.</div>';});}"""
C1="    document.getElementById('titles-overlay').addEventListener('click', function(e){ if (e.target === e.currentTarget) closeTitles(); });"
C2=C1+"""
    document.getElementById('ranking-close').addEventListener('click', closeRanking);
    document.getElementById('btn-close-ranking').addEventListener('click', closeRanking);
    document.getElementById('ranking-overlay').addEventListener('click', function(e){ if (e.target === e.currentTarget) closeRanking(); });"""
D1='    <div class="modo-btn" id="btn-ranking" style="opacity:0.5; opacity:0.5"><span class="icon">🏆</span><div class="info"><div class="title">Classificação</div></div><span class="arrow"></span></div>'
D2='    <div class="modo-btn" id="btn-ranking"><span class="icon">🏆</span><div class="info"><div class="title">Classificação</div></div><span class="arrow"></span></div>'
E1='<button id="btn-close-titles">FECHAR</button></div></div>'
E2=E1+'\n  <div id="ranking-overlay"><div id="ranking-card"><h2>CLASSIFICAÇÃO <button class="close-btn" id="ranking-close">✕</button></h2><div class="ranking-list" id="ranking-list"></div><button id="btn-close-ranking">FECHAR</button></div></div>'
F=[("#titles-overlay,#skins-overlay","#titles-overlay,#ranking-overlay,#skins-overlay"),("#titles-overlay.show,#skins-overlay.show","#titles-overlay.show,#ranking-overlay.show,#skins-overlay.show"),("#titles-card,#skins-card","#titles-card,#ranking-card,#skins-card"),("#titles-card h2,#skins-card h2","#titles-card h2,#ranking-card h2,#skins-card h2"),("#titles-card h2 .close-btn,#skins-card h2 .close-btn","#titles-card h2 .close-btn,#ranking-card h2 .close-btn,#skins-card h2 .close-btn"),("#titles-list,#skins-list","#titles-list,#ranking-list,#skins-list")]
G="""
    .ranking-row{display:flex;align-items:center;gap:8px;padding:10px 8px;border-bottom:1px solid rgba(255,215,140,0.08);font-size:14px}
    .ranking-row.ranking-eu{background:rgba(255,215,140,0.12);border-radius:8px}
    .ranking-pos{font-weight:900;color:#d4a373;min-width:28px}
    .ranking-nome{font-weight:700;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ranking-pat{color:#b8a99a;font-size:12px}
    .ranking-elo{font-weight:900;color:#ffd700}
    .ranking-det{color:#b8a99a;font-size:12px}
"""
try:
    js=open(JS,encoding='utf-8').read();ht=open(HT,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',ht.count(D1)),('E',ht.count(E1))]
for n,c in ck:print(n+':',c)
for i,(a,b) in enumerate(F):print('F%d:'%(i+1),cs.count(a))
print('G:',cs.count('.ranking-row{'))
if not(all(c==1 for n,c in ck)and all(cs.count(a)==1 for a,b in F)and cs.count('.ranking-row{')==0):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,HT,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2)
ht=ht.replace(D1,D2).replace(E1,E2)
for a,b in F:cs=cs.replace(a,b)
cs=cs.rstrip('\n')+'\n'+G
open(JS,'w',encoding='utf-8').write(js);open(HT,'w',encoding='utf-8').write(ht);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,HT,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-42 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
