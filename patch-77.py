# PATCH-77: Classificacao - moldura do top 10
# As linhas do 4o ao 10o lugar ganham moldura dourada discreta.
# O top 3 mantem medalha/cor proprias e a propria linha mantem
# o destaque forte: a regra nova exclui os dois de proposito.
# So 2 pontos: a classe na linha e a regra no CSS.
# Quarta rodada, item 4. Exige o patch-76.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""(p.pos<=3?' ranking-top'+p.pos:'')+(eu?' ranking-eu':'')"""
A2="""(p.pos<=3?' ranking-top'+p.pos:'')+(p.pos<=10?' ranking-top10':'')+(eu?' ranking-eu':'')"""
B1="""    .ranking-compartilhar:active{transform:scale(0.97)}"""
B2=B1+"""
    .ranking-list .ranking-row.ranking-top10:not(.ranking-top1):not(.ranking-top2):not(.ranking-top3):not(.ranking-eu){background:linear-gradient(90deg,rgba(212,163,115,0.13),rgba(212,163,115,0.03));border:1px solid rgba(212,163,115,0.50);border-radius:10px;box-shadow:inset 0 0 0 1px rgba(255,215,140,0.10)}
    .ranking-list .ranking-row.ranking-top10.ranking-top1:not(.ranking-eu),.ranking-list .ranking-row.ranking-top10.ranking-top2:not(.ranking-eu),.ranking-list .ranking-row.ranking-top10.ranking-top3:not(.ranking-eu){box-shadow:0 0 0 1px rgba(255,215,140,0.25),0 0 14px rgba(212,163,115,0.30)}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in cs:
    print('PATCH-77 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',cs.count(B1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2);cs=cs.replace(B1,B2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-77 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
