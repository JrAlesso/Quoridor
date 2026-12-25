# PATCH-117: Posicao unica, sem repetir no empate
# 1o, 2o, 3o, 4o sempre, desempatando por ELO, vitorias e nome.
# Vale na lista, no podio, no card fixo e no perfil.
# Exige o patch-116.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function renderRanking(){"""
A2="""    function posicaoUnica(lista,nome){var ordenada=lista.slice().sort(function(a,b){return (b.e-a.e)||(b.v-a.v)||a.n.localeCompare(b.n);});for(var i=0;i<ordenada.length;i++){if(ordenada[i].n.toLowerCase()===String(nome).toLowerCase())return i+1;}return ordenada.length+1;}
    function renderRanking(){"""
B1="""for(var k=0;k<r.length;k++){r[k].pos=(k>0&&r[k][campo]===r[k-1][campo])?r[k-1].pos:k+1;r[k].ordem=k;}"""
B2="""for(var k=0;k<r.length;k++){r[k].pos=k+1;r[k].ordem=k;}"""
C1="""var elo=numSeguro(s.rankPoints);var pos=1;for(var pi2=0;pi2<lista.length;pi2++){if(lista[pi2].e>elo)pos++;}"""
C2="""var elo=numSeguro(s.rankPoints);var pos=posicaoUnica(lista,currentUser);"""
D1="""var lista=window._rankingJogadores||[];var elo=numSeguro(o.rankPoints);var pos=1,acima=null;for(var i=0;i<lista.length;i++){if(lista[i].e>elo){pos++;if(acima===null||lista[i].e<acima)acima=lista[i].e;}}"""
D2="""var lista=window._rankingJogadores||[];var elo=numSeguro(o.rankPoints);var pos=posicaoUnica(lista,nome),acima=null;for(var i=0;i<lista.length;i++){if(lista[i].e>elo&&(acima===null||lista[i].e<acima))acima=lista[i].e;}"""
E1="""for(var cj=0;cj<listaC.length;cj++){if(listaC[cj].e>eloC)posC++;}"""
E2="""posC=posicaoUnica(listaC,currentUser);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function posicaoUnica(lista,nome){' in js:
    print('PATCH-117 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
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
print('PATCH-117 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
