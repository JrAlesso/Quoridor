# PATCH-107: Medalha no empate
# Com empate, todos na mesma posicao ganhavam a medalha dela
# (tres empatados em 2o = tres pratas, ate o 4o da lista).
# Agora a posicao empatada continua igual pra todos, mas a
# medalha e so das 3 primeiras linhas. Exige o patch-106.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""for(var k=0;k<r.length;k++)r[k].pos=(k>0&&r[k][campo]===r[k-1][campo])?r[k-1].pos:k+1;"""
A2="""for(var k=0;k<r.length;k++){r[k].pos=(k>0&&r[k][campo]===r[k-1][campo])?r[k-1].pos:k+1;r[k].ordem=k;}"""
B1="""var medalha=p.pos===1?'🥇':p.pos===2?'🥈':p.pos===3?'🥉':'';"""
B2="""var medalha=p.ordem===0?'🥇':p.ordem===1?'🥈':p.ordem===2?'🥉':'';"""
C1="""(p.pos<=3?' ranking-top'+p.pos:'')+(p.pos<=10?' ranking-top10':'')"""
C2="""(p.ordem<3?' ranking-top'+(p.ordem+1):'')+(p.ordem<10?' ranking-top10':'')"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'r[k].ordem=k;' in js:
    print('PATCH-107 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
ck=[(n,js.count(a)) for n,a,b in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-107 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
