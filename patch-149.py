# PATCH-149: Busca espera a lista carregar
# Antes do primeiro snapshot, busca avisa aguardando em
# vez de mostrar amigo/bloqueado. Exige o patch-148.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""function buscarAmigo(){var inp=document.getElementById('amigos-busca');var res=document.getElementById('amigos-busca-resultado');if(!inp||!res)return;var termo=inp.value.trim().toLowerCase();"""
A2="""function buscarAmigo(){var inp=document.getElementById('amigos-busca');var res=document.getElementById('amigos-busca-resultado');if(!inp||!res)return;if(!window._relacionadosUids){res.innerHTML='<div style="color:#b8a99a;padding:6px">Carregando amigos...</div>';return;}var termo=inp.value.trim().toLowerCase();"""
B1="""window._amigosUid=meuUid;var desenharAmigos="""
B2="""window._amigosUid=meuUid;window._relacionadosUids=null;var desenharAmigos="""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Carregando amigos...' in js:
    print('PATCH-149 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-149 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
