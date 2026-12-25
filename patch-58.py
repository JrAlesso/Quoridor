# PATCH-58: Classificacao - tocar num jogador abre as estatisticas
# Tocar numa linha da lista ou num jogador do podio abre o card de
# estatisticas dele, igual dentro da partida. Exige o patch-57.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""+(eu?' ranking-eu':'')+'"><span class="ranking-pos">"""
A2="""+(eu?' ranking-eu':'')+'" data-nome="'+p.n+'"><span class="ranking-pos">"""
B1="""return '<div class="podio-col '+cls+'"><div class="podio-medalha">"""
B2="""return '<div class="podio-col '+cls+'" data-nome="'+p.n+'"><div class="podio-medalha">"""
C1="""function animarSkinsPodio(){"""
C2="""function openInspectRanking(nome){var content=document.getElementById('inspect-content');function render(arr){content.innerHTML='';for(var i=0;i<arr.length;i++){var it=document.createElement('div');it.className='inspect-item';it.innerHTML='<span class="label">'+arr[i].label+'</span><span class="value">'+arr[i].value+'</span>';content.appendChild(it);}}function dados(o){return[{label:'Nome',value:nome},{label:'Título',value:o.equippedTitle||'Recruta'},{label:'Patente',value:typeof getRank=='function'?getRank(o.rankPoints):''},{label:'Nível',value:o.level||1},{label:'Partidas',value:o.games||0},{label:'Vitórias',value:o.wins||0},{label:'Derrotas',value:o.losses||0},{label:'Taxa de vitórias',value:(o.games>0?((o.wins/o.games)*100).toFixed(1)+'%':'0%')},{label:'Pontos (ELO)',value:(o.rankPoints||0).toFixed(1)}];}document.getElementById('inspect-card').classList.remove('rotated');document.getElementById('inspect-overlay').classList.add('show');if(typeof currentUser!='undefined'&&nome===currentUser){render(dados(getStats()));return;}render([{label:'Nome',value:nome},{label:'Status',value:'⏳ Carregando...'}]);db.collection('usernames').doc(nome.toLowerCase()).get().then(function(nickDoc){if(!nickDoc.exists){render([{label:'Nome',value:nome},{label:'Status',value:'❌ Usuário não encontrado'}]);return null;}return db.collection('users').doc(nickDoc.data().uid).get();}).then(function(userDoc){if(!userDoc)return;if(!userDoc.exists){render([{label:'Nome',value:nome},{label:'Status',value:'❌ Dados não encontrados'}]);return;}render(dados((userDoc.data().stats)||{}));}).catch(function(){render([{label:'Nome',value:nome},{label:'Status',value:'❌ Erro ao carregar'}]);});}
    function animarSkinsPodio(){"""
D1="""document.getElementById('ranking-busca').addEventListener('input',function(e){clearTimeout(window.rankingBuscaTimer);window.rankingBuscaTimer=setTimeout(function(){window.rankingBusca=e.target.value.trim();renderRanking();},300);});"""
D2=D1+"""
    document.getElementById('ranking-overlay').addEventListener('click',function(e){var el=e.target.closest?e.target.closest('[data-nome]'):null;if(el)openInspectRanking(el.getAttribute('data-nome'));});"""
E1="""    .ranking-titulo{color:#d4a373;font-style:italic;font-weight:700}"""
E2=E1+"""
    .ranking-row[data-nome],.podio-col[data-nome]{cursor:pointer}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in js and E2 in cs:
    print('PATCH-58 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',js.count(D1)),('E',cs.count(E1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2).replace(D1,D2);cs=cs.replace(E1,E2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-58 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
