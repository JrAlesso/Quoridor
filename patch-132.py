# PATCH-132: Amigos usa o uid real do login
# O pedido era recusado porque o codigo usava um ID guardado
# que podia estar velho. Agora usa o uid do Firebase Auth,
# que e quem as regras conferem. Exige o patch-131.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function amizadeId(uidA,uidB){"""
A2="""    function meuUidAmigos(){try{var u=firebase.auth().currentUser;if(u&&u.uid)return u.uid;}catch(e){}return window.currentUserId||null;}
    function amizadeId(uidA,uidB){"""
B1="""function pedirAmizade(nome,btn){var meuUid=window.currentUserId,"""
B2="""function pedirAmizade(nome,btn){var meuUid=meuUidAmigos(),"""
C1="""function botaoAmizade(nome,content){var meuUid=window.currentUserId,"""
C2="""function botaoAmizade(nome,content){var meuUid=meuUidAmigos(),"""
D1="""if(!l)return;var meuUid=window.currentUserId;if(!meuUid){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Entre na sua conta pra ver os amigos.</div>';return;}"""
D2="""if(!l)return;var meuUid=meuUidAmigos();if(!meuUid){l.innerHTML='<div style="text-align:center;padding:20px;color:#b8a99a">Entre na sua conta pra ver os amigos.</div>';return;}"""
E1="""        var uid=window.currentUserId||null;"""
E2="""        var uid=meuUidAmigos();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function meuUidAmigos(){' in js:
    print('PATCH-132 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-132 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
