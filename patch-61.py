# PATCH-61: Classificacao - barra de progresso da patente
# No card fixo, embaixo do "faltam X ELO", aparece uma barrinha com
# o progresso dentro da patente atual e a proxima patente.
# Terceira rodada, item 1. So visual. Exige o patch-60.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""obterPatente(elo):null;var pat=patObj?patObj.nomeCompleto:'';"""
A2=A1+"""var proxPat=typeof obterProximaPatente=='function'?obterProximaPatente(elo):null;var progPat=typeof obterProgresso=='function'?Math.round(obterProgresso(elo)):0;"""
B1="""'</span></span><span class="ranking-elo">'+elo"""
B2="""'</span><span class="ranking-progresso"><span class="ranking-progresso-fill" style="width:'+progPat+'%"></span></span><span class="ranking-progresso-txt">'+(proxPat?pat+' → '+proxPat+' • '+progPat+'%':'👑 Patente máxima')+'</span></span><span class="ranking-elo">'+elo"""
C1="""    .ranking-faltam{color:#ffd700;font-size:12px;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}"""
C2=C1+"""
    .ranking-progresso{display:block;height:6px;background:rgba(255,215,140,0.15);border-radius:999px;overflow:hidden;margin-top:5px}
    .ranking-progresso-fill{display:block;height:100%;background:linear-gradient(90deg,#d4a373,#ffd700);border-radius:999px}
    .ranking-progresso-txt{color:#b8a99a;font-size:11px;font-weight:700}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in cs:
    print('PATCH-61 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',cs.count(C1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2);cs=cs.replace(C1,C2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-61 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
