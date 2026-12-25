# PATCH-91: Correcao da auditoria I2 - empate conta posicao diferente
# Com ELO empatado, a lista numerava 1, 2, 3 na ordem que o
# Firestore devolvia e o card dizia "1o, voce esta no topo" pra
# todos. Agora empatados dividem a mesma posicao, igual ao card,
# e a ordem entre eles e fixa: mais vitorias, depois nome.
# Exige o patch-90.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""r.sort(function(a,b){return (b[campo]-a[campo])||(b.e-a.e);});for(var k=0;k<r.length;k++)r[k].pos=k+1;"""
A2="""r.sort(function(a,b){return (b[campo]-a[campo])||(b.e-a.e)||(b.v-a.v)||a.n.localeCompare(b.n);});for(var k=0;k<r.length;k++)r[k].pos=(k>0&&r[k][campo]===r[k-1][campo])?r[k-1].pos:k+1;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js:
    print('PATCH-91 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-91 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
