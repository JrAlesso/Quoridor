# PATCH-53: Classificacao - busca por nome
# Campo de busca embaixo das abas: digitar filtra a lista pelo nome
# (sem diferenciar maiuscula nem acento), mantendo a posicao real
# de cada jogador na ordem atual. Acha ate quem esta fora do top
# 100. Limpar o campo volta a lista normal. Exige o patch-52.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');HT=os.path.join(R,'public','index.html');CS=os.path.join(R,'public','style.css')
A1="""var campo=window.rankingOrdem=='vitorias'?'v':window.rankingOrdem=='nivel'?'nv':'e';r.sort(function(a,b){return (b[campo]-a[campo])||(b.e-a.e);});"""
A2=A1+"""for(var k=0;k<r.length;k++)r[k].pos=k+1;var busca=(window.rankingBusca||'').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');if(busca)r=r.filter(function(p){return p.n.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').indexOf(busca)>=0;});"""
B1="""if(!r.length){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Nenhum jogador ainda.</div>';return;}"""
B2="""if(!r.length){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">'+(busca?'Nenhum jogador com esse nome.':'Nenhum jogador ainda.')+'</div>';renderRankingEu();return;}"""
C1="""var medalha=i===0?'🥇':i===1?'🥈':i===2?'🥉':'';h+='<div class="ranking-row'+(i<3?' ranking-top'+(i+1):'')+(eu?' ranking-eu':'')+'"><span class="ranking-pos">'+(medalha||((i+1)+'º'))+'</span>"""
C2="""var medalha=p.pos===1?'🥇':p.pos===2?'🥈':p.pos===3?'🥉':'';h+='<div class="ranking-row'+(p.pos<=3?' ranking-top'+p.pos:'')+(eu?' ranking-eu':'')+'"><span class="ranking-pos">'+(medalha||(p.pos+'º'))+'</span>"""
D1="""document.querySelectorAll('.ranking-aba').forEach(function(b){b.addEventListener('click',function(){mudarOrdemRanking(b.getAttribute('data-ordem'));});});"""
D2=D1+"""
    document.getElementById('ranking-busca').addEventListener('input',function(e){clearTimeout(window.rankingBuscaTimer);window.rankingBuscaTimer=setTimeout(function(){window.rankingBusca=e.target.value.trim();renderRanking();},300);});"""
E1="""function closeRanking(){document.getElementById('ranking-overlay').classList.remove('show');}"""
E2="""function closeRanking(){document.getElementById('ranking-overlay').classList.remove('show');window.rankingBusca='';var b=document.getElementById('ranking-busca');if(b)b.value='';}"""
F1="""<div class="ranking-abas"><button class="ranking-aba ativa" data-ordem="elo">ELO</button><button class="ranking-aba" data-ordem="vitorias">Vitórias</button><button class="ranking-aba" data-ordem="nivel">Nível</button></div>"""
F2=F1+"""<div class="ranking-busca-wrap"><input id="ranking-busca" type="text" placeholder="🔎 Buscar jogador..." autocomplete="off"></div>"""
G1="""    .ranking-aba.ativa{background:rgba(255,215,140,0.22);color:#ffd700;border-color:#d4a373}"""
G2=G1+"""
    .ranking-busca-wrap{display:flex;justify-content:center;margin:0 0 12px}
    #ranking-busca{width:100%;max-width:320px;background:rgba(255,215,140,0.08);border:1px solid rgba(212,163,115,0.35);border-radius:999px;color:#f0e6d3;font-size:14px;padding:9px 16px;outline:none;text-align:center}
    #ranking-busca::placeholder{color:#b8a99a}
    #ranking-busca:focus{border-color:#d4a373}"""
try:
    js=open(JS,encoding='utf-8').read();ht=open(HT,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in js and E2 in js and F2 in ht and G2 in cs:
    print('PATCH-53 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',js.count(D1)),('E',js.count(E1)),('F',ht.count(F1)),('G',cs.count(G1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,HT,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2).replace(D1,D2).replace(E1,E2);ht=ht.replace(F1,F2);cs=cs.replace(G1,G2)
open(JS,'w',encoding='utf-8').write(js);open(HT,'w',encoding='utf-8').write(ht);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,HT,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-53 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
