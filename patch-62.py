# PATCH-62: Classificacao - aba de aproveitamento
# Quarta aba de ordenacao: Aproveitamento, ordenando pelo % de
# vitorias com desempate por ELO. O podio mostra o % nessa aba.
# Terceira rodada, item 2. Exige o patch-61.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');HT=os.path.join(R,'public','index.html');CS=os.path.join(R,'public','style.css')
A1="""st:t.streak||0"""
A2="""st:t.streak||0,pc:t.games?(t.wins/t.games):0"""
B1="""window.rankingOrdem=='nivel'?'nv':'e'"""
B2="""window.rankingOrdem=='nivel'?'nv':window.rankingOrdem=='aproveitamento'?'pc':'e'"""
C1="""ordem=='nivel'?'Nv '+p.nv:p.e+' ELO'"""
C2="""ordem=='nivel'?'Nv '+p.nv:ordem=='aproveitamento'?(p.j?Math.round(p.v/p.j*100):0)+'%':p.e+' ELO'"""
D1="""data-ordem="nivel">Nível</button></div>"""
D2="""data-ordem="nivel">Nível</button><button class="ranking-aba" data-ordem="aproveitamento">Aproveitamento</button></div>"""
E1="""    .ranking-abas{display:flex;gap:8px;justify-content:center;margin:0 0 12px}"""
E2="""    .ranking-abas{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:0 0 12px}"""
F1="""font-weight:800;font-size:13px;padding:7px 16px;border-radius:999px;cursor:pointer}"""
F2="""font-weight:800;font-size:12px;padding:7px 12px;border-radius:999px;cursor:pointer}"""
try:
    js=open(JS,encoding='utf-8').read();ht=open(HT,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in ht and E2 in cs and F2 in cs:
    print('PATCH-62 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',ht.count(D1)),('E',cs.count(E1)),('F',cs.count(F1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,HT,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2);ht=ht.replace(D1,D2);cs=cs.replace(E1,E2).replace(F1,F2)
open(JS,'w',encoding='utf-8').write(js);open(HT,'w',encoding='utf-8').write(ht);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,HT,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-62 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
