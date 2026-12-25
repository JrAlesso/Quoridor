# PATCH-120: Auditoria - bug do topo no empate + codigo morto
# 1) Perfil: "proximo colocado" usa o jogador logo acima na
#    ordem unica; empatado em ELO nao diz mais que esta no topo.
# 2) Remove o campo pcm morto da coleta (minimo de partidas
#    do aproveitamento foi removido no patch-109).
# Exige o patch-119.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""var pos=posicaoUnica(lista,nome),acima=null;for(var i=0;i<lista.length;i++){if(lista[i].e>elo&&(acima===null||lista[i].e<acima))acima=lista[i].e;}"""
A2="""var pos=posicaoUnica(lista,nome);var ordenada=lista.slice().sort(function(a,b){return (b.e-a.e)||(b.v-a.v)||a.n.localeCompare(b.n);});var acima=pos>1&&ordenada[pos-2]?ordenada[pos-2].e:null;"""
B1="""pcm:numSeguro(t.games)>=10?Math.min(1,numSeguro(t.wins)/numSeguro(t.games)):-1,"""
B2=""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'ordenada[pos-2]' in js:
    print('PATCH-120 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-120 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
