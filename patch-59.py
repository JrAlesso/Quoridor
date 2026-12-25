# PATCH-59: Classificacao - sequencia de vitorias com fogo
# Quem emendar 3 vitorias seguidas ou mais ganha um 🔥 com o numero
# da sequencia do lado do nome, na lista e no card fixo. So visual.
# Exige o patch-58.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""tt:t.equippedTitle||'Recruta'"""
A2="""tt:t.equippedTitle||'Recruta',st:t.streak||0"""
B1="""ranking-nome">'+p.n+(eu?' (você)':'')+'</span>"""
B2="""ranking-nome">'+p.n+(eu?' (você)':'')+(p.st>=3?' <span class="ranking-streak">🔥'+p.st+'</span>':'')+'</span>"""
C1="""ranking-nome">'+currentUser+' (você)</span>"""
C2="""ranking-nome">'+currentUser+' (você)'+((s.streak||0)>=3?' <span class="ranking-streak">🔥'+s.streak+'</span>':'')+'</span>"""
D1="""    .ranking-row[data-nome],.podio-col[data-nome]{cursor:pointer}"""
D2=D1+"""
    .ranking-streak{color:#ff9f43;font-weight:900;font-size:13px}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in cs:
    print('PATCH-59 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-59 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
