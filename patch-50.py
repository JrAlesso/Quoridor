# PATCH-50: Classificacao - card fixo da propria posicao
# Embaixo da lista aparece um card fixo com a posicao do jogador
# logado, mesmo fora do top 100. A posicao conta quantos tem ELO
# maior que o dele. Exige o patch-49 aplicado.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');HT=os.path.join(R,'public','index.html');CS=os.path.join(R,'public','style.css')
A1="""l.innerHTML=h;}).catch"""
A2="""l.innerHTML=h;renderRankingEu();}).catch"""
B1="""}).catch(function(){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Não foi possível carregar a classificação.</div>';});}"""
B2=B1+r"""
    function renderRankingEu(){var c=document.getElementById('ranking-eu-card');if(!c)return;if(typeof currentUser=='undefined'||!currentUser){c.style.display='none';return;}var s=typeof getStats=='function'?getStats():{};var elo=typeof s.rankPoints=='number'?s.rankPoints:0;db.collection('users').where('stats.rankPoints','>',elo).get().then(function(q){var pos=q.size+1;var patObj=typeof obterPatente=='function'?obterPatente(elo):null;var pat=patObj?patObj.nomeCompleto:'';var patClasse=patObj?' pat-'+patObj.nome.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f-]/g,''):'';c.innerHTML='<div class="ranking-row"><span class="ranking-pos">'+pos+'º</span><span class="ranking-avatar">'+currentUser.charAt(0).toUpperCase()+'</span><span class="ranking-info"><span class="ranking-nome">'+currentUser+' (você)</span><span class="ranking-sub">'+(pat?'<span class="ranking-patente'+patClasse+'">'+pat+'</span> • ':'')+(s.wins||0)+'V • Nv '+(s.level||1)+'</span></span><span class="ranking-elo">'+elo+'<span class="ranking-elo-label">ELO</span></span></div>';c.style.display='block';}).catch(function(){c.style.display='none';});}"""
C1="""<button id="btn-close-ranking">FECHAR</button>"""
C2="""<div id="ranking-eu-card" style="display:none"></div>"""+C1
D1="""    .ranking-subtitulo{text-align:center;color:#b8a99a;font-size:13px;font-weight:700;letter-spacing:0.4px;margin:-4px 0 12px}"""
D2=D1+"""
    #ranking-eu-card{margin-top:12px;padding-top:12px;border-top:1px solid rgba(212,163,115,0.35)}
    #ranking-eu-card .ranking-row{background:rgba(255,215,140,0.16);border:2px solid #d4a373;border-radius:10px;box-shadow:0 0 12px rgba(212,163,115,0.35)}"""
try:
    js=open(JS,encoding='utf-8').read();ht=open(HT,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in ht and D2 in cs:
    print('PATCH-50 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',ht.count(C1)),('D',cs.count(D1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,HT,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2);ht=ht.replace(C1,C2);cs=cs.replace(D1,D2)
open(JS,'w',encoding='utf-8').write(js);open(HT,'w',encoding='utf-8').write(ht);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,HT,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-50 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
