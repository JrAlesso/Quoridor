# PATCH-52: Classificacao - abas de ordenacao (ELO/vitorias/nivel)
# Tres botoes embaixo do subtitulo: ELO, Vitorias e Nivel. Tocar
# numa aba reordena a lista (top 100 daquele criterio, desempate
# por ELO). A busca passa a trazer as contas e ordenar no aparelho,
# pra ninguem sumir da lista por faltar um campo. O card fixo da
# propria posicao continua sendo por ELO. Exige o patch-51.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');HT=os.path.join(R,'public','index.html');CS=os.path.join(R,'public','style.css')
A1="""db.collection('users').orderBy('stats.rankPoints','desc').limit(100).get()"""
A2="""db.collection('users').get()"""
B1="""r.sort(function(a,b){return b.e-a.e;});"""
B2="""var campo=window.rankingOrdem=='vitorias'?'v':window.rankingOrdem=='nivel'?'nv':'e';r.sort(function(a,b){return (b[campo]-a[campo])||(b.e-a.e);});"""
C1="""function renderRankingEu(){"""
C2="""function mudarOrdemRanking(o){window.rankingOrdem=o;var abas=document.querySelectorAll('.ranking-aba');for(var i=0;i<abas.length;i++){abas[i].classList.toggle('ativa',abas[i].getAttribute('data-ordem')===o);}renderRanking();}
    function renderRankingEu(){"""
D1="""document.getElementById('ranking-close').addEventListener('click', closeRanking);"""
D2=D1+"""
    document.querySelectorAll('.ranking-aba').forEach(function(b){b.addEventListener('click',function(){mudarOrdemRanking(b.getAttribute('data-ordem'));});});"""
E1="""<div class="ranking-subtitulo" id="ranking-subtitulo">Top 100</div>"""
E2=E1+"""<div class="ranking-abas"><button class="ranking-aba ativa" data-ordem="elo">ELO</button><button class="ranking-aba" data-ordem="vitorias">Vitórias</button><button class="ranking-aba" data-ordem="nivel">Nível</button></div>"""
F1="""    #ranking-eu-card .ranking-row{background:rgba(255,215,140,0.16);border:2px solid #d4a373;border-radius:10px;box-shadow:0 0 12px rgba(212,163,115,0.35)}"""
F2=F1+"""
    .ranking-abas{display:flex;gap:8px;justify-content:center;margin:0 0 12px}
    .ranking-aba{background:rgba(255,215,140,0.08);border:1px solid rgba(212,163,115,0.35);color:#b8a99a;font-weight:800;font-size:13px;padding:7px 16px;border-radius:999px;cursor:pointer}
    .ranking-aba.ativa{background:rgba(255,215,140,0.22);color:#ffd700;border-color:#d4a373}"""
try:
    js=open(JS,encoding='utf-8').read();ht=open(HT,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in js and E2 in ht and F2 in cs:
    print('PATCH-52 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',js.count(D1)),('E',ht.count(E1)),('F',cs.count(F1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,HT,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2).replace(D1,D2);ht=ht.replace(E1,E2);cs=cs.replace(F1,F2)
open(JS,'w',encoding='utf-8').write(js);open(HT,'w',encoding='utf-8').write(ht);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,HT,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-52 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
