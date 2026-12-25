# PATCH-43: nome misturado entre contas (manu duas vezes na Classificacao)
# Causa: com duas contas em duas abas, o Auth e de uma conta e o
# currentUser e da outra; a sincronizacao gravava nome/stats de uma
# no documento da outra. Correcao cirurgica, so script.js:
# A) iniciarJogoOnline so sincroniza se o Auth for desta conta.
# B) updateUserStats so grava no Firestore se o Auth for desta conta.
# C) desistir (-50) so grava se o Auth for desta conta.
# D) login corrige o nome gravado se nao bater com a conta que entrou
#    (2 copias do loginUser, as duas corrigidas).
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="        if (_auSync && currentUser) {"
A2="        if (_auSync && currentUser && window.currentUserId && _auSync.uid === window.currentUserId) { // PATCH-43: so sincroniza se o Auth for desta conta"
B1="        var authUser = firebase.auth().currentUser;\n\n        if (authUser) {"
B2="        var authUser = firebase.auth().currentUser;\n\n        if (authUser && window.currentUserId && authUser.uid === window.currentUserId) { // PATCH-43: so grava se o Auth for desta conta"
C1="            if (_uid) db.collection('users').doc(_uid).set({ stats: _st,"
C2="            if (_uid && window.currentUserId && _uid === window.currentUserId) db.collection('users').doc(_uid).set({ stats: _st,"
D1="            displayName = data.username || username;"
D2=D1+"\n            if (data.username && data.username.toLowerCase() !== username.toLowerCase()) { displayName = username; db.collection('users').doc(user.uid).set({ username: username, normalizedUsername: username.toLowerCase() }, { merge: true }).catch(function(){}); } // PATCH-43: corrige nome misturado de outra conta"
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
ck=[('A',js.count(A1),1),('B',js.count(B1),1),('C',js.count(C1),1),('D',js.count(D1),2)]
for n,c,exp in ck:print(n+':',c)
if not all(c==exp for n,c,exp in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2).replace(C1,C2).replace(D1,D2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-43 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
