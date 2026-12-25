# PATCH-142: Lista de Amigos sem piscar
# Sinal de presenca so redesenha com os dados guardados,
# sem limpar a lista nem reinscrever o listener.
# Exige o patch-141.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""window._amigosOff=db.collection('amizades').where('membros','array-contains',meuUid).onSnapshot(function(s){var l=document.getElementById('amigos-list');"""
A2="""var desenharAmigos=function(s){var l=document.getElementById('amigos-list');"""
B1="""l.innerHTML=h;pintarSkinsRanking(l);},function(){var l2=document.getElementById('amigos-list');"""
B2="""l.innerHTML=h;pintarSkinsRanking(l);};window._amigosDesenhar=desenharAmigos;window._amigosOff=db.collection('amizades').where('membros','array-contains',meuUid).onSnapshot(function(s){window._amigosSnap=s;desenharAmigos(s);},function(){var l2=document.getElementById('amigos-list');"""
C1="""if(oa&&oa.classList.contains('show')){window._amigosForcar=true;renderAmigos();}"""
C2="""if(oa&&oa.classList.contains('show')){if(window._amigosSnap&&window._amigosDesenhar)window._amigosDesenhar(window._amigosSnap);else renderAmigos();}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'window._amigosDesenhar=desenharAmigos' in js:
    print('PATCH-142 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-142 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
