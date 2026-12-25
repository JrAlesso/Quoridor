# PATCH-108: Quinta rodada 2 - aviso de subida de posicao
# Ao abrir a Classificacao, se a posicao mudou desde a ultima
# vez, aparece um aviso: subiu ou desceu quantas posicoes.
# Uma vez por abertura. Exige o patch-107.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function openRanking(){window._rankingMinhaPos=null;"""
A2="""    function openRanking(){window._rankingMinhaPos=null;window._rankingAvisoPos=false;"""
B1="""window._rankingMinhaPos=pos;"""
B2="""window._rankingMinhaPos=pos;if(!window._rankingAvisoPos&&posAnt&&posAnt!==pos&&typeof avisoDesafio=='function'){window._rankingAvisoPos=true;avisoDesafio(pos<posAnt?'🎉 Você subiu '+(posAnt-pos)+(posAnt-pos===1?' posição':' posições')+'! Agora está em '+pos+'º.':'Você desceu '+(pos-posAnt)+(pos-posAnt===1?' posição':' posições')+'. Agora está em '+pos+'º.');}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_rankingAvisoPos' in js:
    print('PATCH-108 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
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
print('PATCH-108 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
