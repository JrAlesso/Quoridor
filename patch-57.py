# PATCH-57: Classificacao - titulo do jogador na linha
# A linha de cada jogador e o card fixo mostram o titulo equipado
# antes da patente, em italico dourado: "Recruta - Bronze V - ...".
# So visual. Exige o patch-56.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""sk:t.equippedSkin||'classic'"""
A2="""sk:t.equippedSkin||'classic',tt:t.equippedTitle||'Recruta'"""
B1="""<span class="ranking-sub">'+(pat?'<span class="ranking-patente'+patClasse+'">'+pat+'</span> • ':'')+p.v"""
B2="""<span class="ranking-sub"><span class="ranking-titulo">'+p.tt+'</span> • '+(pat?'<span class="ranking-patente'+patClasse+'">'+pat+'</span> • ':'')+p.v"""
C1="""<span class="ranking-sub">'+(pat?'<span class="ranking-patente'+patClasse+'">'+pat+'</span> • ':'')+(s.wins"""
C2="""<span class="ranking-sub"><span class="ranking-titulo">'+(s.equippedTitle||'Recruta')+'</span> • '+(pat?'<span class="ranking-patente'+patClasse+'">'+pat+'</span> • ':'')+(s.wins"""
D1="""    .podio-avatar.ranking-avatar-emoji{font-size:24px}"""
D2=D1+"""
    .ranking-titulo{color:#d4a373;font-style:italic;font-weight:700}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in js and D2 in cs:
    print('PATCH-57 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-57 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
