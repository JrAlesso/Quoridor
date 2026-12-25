# PATCH-75: Classificacao - card fixo volta
# A funcao das bolinhas ficou dentro do cartao do jogador, e o
# card fixo da propria posicao nao enxergava ela, quebrando a
# montagem do card. Agora a funcao fica fora, visivel pros dois.
# Exige o patch-74.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
DEF="""function ultimasBolinhas(o){var h=(o&&o.history)||[];var ult=h.slice(0,5).reverse();if(!ult.length)return '—';return ult.map(function(x){return x.result==='Vitória'?'🟢':'🔴';}).join('');}"""
A1=DEF+"""function comparacao(o){"""
A2="""function comparacao(o){"""
B1="""    function openInspectRanking(nome){"""
B2="""    """+DEF+"""
    function openInspectRanking(nome){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if B2 in js and A1 not in js:
    print('PATCH-75 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-75 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
