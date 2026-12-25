# PATCH-60: Classificacao - faltam X ELO no card fixo
# No card fixo da propria posicao aparece quantos ELO faltam pra
# passar o jogador logo acima. Se ja estiver no topo, avisa.
# Ultimo item da segunda rodada. So visual. Exige o patch-59.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""db.collection('users').where('stats.rankPoints','>',elo).get().then(function(q){var pos=q.size+1;"""
A2=A1+"""var acima=null;q.forEach(function(d){var st=(d.data()||{}).stats||{};var e=typeof st.rankPoints=='number'?st.rankPoints:null;if(e!==null&&e>elo&&(acima===null||e<acima))acima=e;});var faltam=acima===null?0:(acima-elo+1);"""
B1="""+'% • Nv '+(s.level||1)+'</span></span><span class="ranking-elo">"""
B2="""+'% • Nv '+(s.level||1)+'</span><span class="ranking-faltam">'+(acima===null?'👑 Você está no topo!':'Faltam '+faltam+' ELO pra passar o '+(pos-1)+'º colocado')+'</span></span><span class="ranking-elo">"""
C1="""    .ranking-streak{color:#ff9f43;font-weight:900;font-size:13px}"""
C2=C1+"""
    .ranking-faltam{color:#ffd700;font-size:12px;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in cs:
    print('PATCH-60 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-60 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
