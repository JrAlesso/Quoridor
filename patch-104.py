# PATCH-104: Cosmeticos C5+C12
# Fechar a Classificacao volta pra aba ELO (igual busca e filtro
# ja limpavam), e tocar de novo num jogador recem-visto abre o
# perfil na hora, sem reler do Firestore por 30 segundos.
# Exige o patch-103.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""window.rankingFiltroPatente='';var f=document.getElementById('ranking-filtro-patente');if(f)f.value='';}"""
A2="""window.rankingFiltroPatente='';var f=document.getElementById('ranking-filtro-patente');if(f)f.value='';window.rankingOrdem='elo';document.querySelectorAll('.ranking-aba').forEach(function(bt){bt.classList.toggle('ativa',bt.getAttribute('data-ordem')==='elo');});}"""
B1="""render([{label:'Nome',value:nome},{label:'Status',value:'⏳ Carregando...'}]);(function(){"""
B2="""var _cache=(window._perfilCache||{})[nome.toLowerCase()];if(_cache&&Date.now()-_cache.em<30000){render(dados(_cache.stats),true);return;}render([{label:'Nome',value:nome},{label:'Status',value:'⏳ Carregando...'}]);(function(){"""
C1="""render(dados((userDoc.data().stats)||{}),true);"""
C2="""var _statsPerfil=(userDoc.data().stats)||{};window._perfilCache=window._perfilCache||{};window._perfilCache[nome.toLowerCase()]={em:Date.now(),stats:_statsPerfil};render(dados(_statsPerfil),true);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_perfilCache' in js:
    print('PATCH-104 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-104 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
