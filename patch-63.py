# PATCH-63: Classificacao - filtro por patente
# Seletor embaixo da busca: escolher uma patente mostra so quem
# esta nela, mantendo a posicao real. O podio some com o filtro
# ativo. Terceira rodada, item 3. Exige o patch-62.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');HT=os.path.join(R,'public','index.html');CS=os.path.join(R,'public','style.css')
A1="""indexOf(busca)>=0;});"""
A2=A1+"""var filtroPat=window.rankingFiltroPatente||'';if(filtroPat)r=r.filter(function(p){return typeof obterPatente=='function'&&obterPatente(p.e).nome===filtroPat;});"""
B1="""if((window.rankingBusca||'').trim()||!r.length){c.style.display='none';return;}"""
B2="""if((window.rankingBusca||'').trim()||window.rankingFiltroPatente||!r.length){c.style.display='none';return;}"""
C1="""(busca?'Nenhum jogador com esse nome.':'Nenhum jogador ainda.')"""
C2="""(busca||filtroPat?'Nenhum jogador encontrado.':'Nenhum jogador ainda.')"""
D1="""document.getElementById('ranking-overlay').addEventListener('click',function(e){var el=e.target.closest?e.target.closest('[data-nome]'):null;if(el)openInspectRanking(el.getAttribute('data-nome'));});"""
D2=D1+"""
    document.getElementById('ranking-filtro-patente').addEventListener('change',function(e){window.rankingFiltroPatente=e.target.value;renderRanking();});"""
E1="""window.rankingBusca='';var b=document.getElementById('ranking-busca');if(b)b.value='';}"""
E2="""window.rankingBusca='';var b=document.getElementById('ranking-busca');if(b)b.value='';window.rankingFiltroPatente='';var f=document.getElementById('ranking-filtro-patente');if(f)f.value='';}"""
F1="""<div class="ranking-busca-wrap"><input id="ranking-busca" type="text" placeholder="🔎 Buscar jogador..." autocomplete="off"></div>"""
F2=F1+"""<div class="ranking-filtro-wrap"><select id="ranking-filtro-patente"><option value="">Todas as patentes</option><option>Bronze</option><option>Prata</option><option>Ouro</option><option>Platina</option><option>Diamante</option><option>Mestre</option><option>Grão-Mestre</option><option>Lenda</option><option>Mito</option><option>Épico</option><option>Lendário</option><option>Imortal</option></select></div>"""
G1="""    .ranking-progresso-txt{color:#b8a99a;font-size:11px;font-weight:700}"""
G2=G1+"""
    .ranking-filtro-wrap{display:flex;justify-content:center;margin:0 0 12px}
    #ranking-filtro-patente{background:rgba(255,215,140,0.08);border:1px solid rgba(212,163,115,0.35);border-radius:999px;color:#f0e6d3;font-size:13px;font-weight:700;padding:8px 14px;outline:none;text-align:center}
    #ranking-filtro-patente option{background:#2a2118;color:#f0e6d3}"""
try:
    js=open(JS,encoding='utf-8').read();ht=open(HT,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in js and E2 in js and F2 in ht and G2 in cs:
    print('PATCH-63 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-63 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
