# PATCH-64: Classificacao - seta de posicao no card fixo
# Do lado da sua posicao aparece ▲ ou ▼ com quantas posicoes voce
# subiu ou desceu desde a ultima vez que abriu a Classificacao.
# A posicao anterior fica guardada no aparelho, por conta.
# Terceira rodada, item 4. Exige o patch-63.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""function openRanking(){var l="""
A2="""function openRanking(){try{window.rankingPosAnterior=parseInt(localStorage.getItem('quoridor_ranking_pos_'+(typeof currentUser!='undefined'?currentUser:''))||'',10)||null;}catch(e){window.rankingPosAnterior=null;}var l="""
B1="""then(function(q){var pos=q.size+1;"""
B2=B1+"""var posAnt=window.rankingPosAnterior;var setaPos='';if(posAnt&&posAnt!==pos){setaPos=pos<posAnt?' <span class="ranking-seta-sobe">▲'+(posAnt-pos)+'</span>':' <span class="ranking-seta-desce">▼'+(pos-posAnt)+'</span>';}try{localStorage.setItem('quoridor_ranking_pos_'+currentUser,String(pos));}catch(e){}"""
C1="""<span class="ranking-pos">'+pos+'º</span>'+rankingAvatarHtml(currentUser"""
C2="""<span class="ranking-pos">'+pos+'º</span>'+setaPos+rankingAvatarHtml(currentUser"""
D1="""    #ranking-filtro-patente option{background:#2a2118;color:#f0e6d3}"""
D2=D1+"""
    .ranking-seta-sobe{color:#10b981;font-weight:900;font-size:13px}
    .ranking-seta-desce{color:#e94560;font-weight:900;font-size:13px}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in cs:
    print('PATCH-64 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',js.count(C1)),('D',cs.count(D1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2);cs=cs.replace(D1,D2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-64 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
