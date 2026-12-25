# PATCH-170: Sala com donos
# Grava uid1/uid2 na sala pra regra do Firestore travar
# escrita so pros dois jogadores. Exige o patch-169.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      var dados = {
        jogador1: nomeJogador,"""
A2="""      var dados = {
        jogador1: nomeJogador,
        uid1: (typeof firebase !== 'undefined' && firebase.auth && firebase.auth().currentUser) ? firebase.auth().currentUser.uid : '',
        uid2: '',"""
B1="""        var _entrada = { jogador2: nomeJogador,"""
B2="""        var _entrada = { jogador2: nomeJogador, uid2: (typeof firebase !== 'undefined' && firebase.auth && firebase.auth().currentUser) ? firebase.auth().currentUser.uid : '',"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'uid1:' in js:
    print('PATCH-170 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-170 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
