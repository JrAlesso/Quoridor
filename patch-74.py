# PATCH-74: Classificacao - bolinhas abaixo das informacoes
# No cartao do jogador, "Ultimas partidas" sai de cima de
# "Pontos (ELO)" e vai pra depois de todas as informacoes,
# antes da comparacao. Exige o patch-73.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""{label:'Últimas partidas',value:ultimasBolinhas(o)},"""
A2=""
B1="""{label:'Pontos (ELO)',value:(o.rankPoints||0).toFixed(1)}]"""
B2="""{label:'Pontos (ELO)',value:(o.rankPoints||0).toFixed(1)},{label:'Últimas partidas',value:ultimasBolinhas(o)}]"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if B2 in js:
    print('PATCH-74 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-74 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
