# PATCH-248: Identidade — cliente nao grava mais emailAuth
# Remove as 14 gravacoes de emailAuth (users/usernames, todas as
# camadas duplicadas de cadastro/reparo) e, no sync pos-login,
# apaga o emailAuth legado dos dois docs SOMENTE se o e-mail do
# Auth for o derivado do nome (u<hex>@...) — conta legada com
# e-mail fora do padrao mantem o campo, senao o proximo login
# nao acharia o e-mail. Leitura legada (pushEmail) fica.
# Ordem: aplicar/publicar ANTES das regras fase6 (fase5 aceita
# cliente novo; fase6 recusa emailAuth novo/alterado).
import sys,shutil,subprocess,datetime,os,re
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""            var doc = await db.collection('users').doc(uid).get();
            if (doc.exists) {"""
A2="""            var doc = await db.collection('users').doc(uid).get();
            if (doc.exists) {
                // PATCH-248: limpa emailAuth legado se o e-mail do
                // Auth e o derivado do nome (login nao depende dele)
                try {
                    var _au248 = firebase.auth().currentUser;
                    var _em248 = _au248 && _au248.email;
                    var _der248 = (typeof usernameToAuthEmail === 'function') ? usernameToAuthEmail(currentUser) : null;
                    if (_au248 && _au248.uid === uid && _em248 && _der248 && _em248.toLowerCase() === _der248) {
                        var _del248 = firebase.firestore.FieldValue.delete();
                        db.collection('users').doc(uid).set({ emailAuth: _del248 }, { merge: true }).catch(function(){});
                        db.collection('usernames').doc(String(currentUser).toLowerCase()).set({ emailAuth: _del248 }, { merge: true }).catch(function(){});
                    }
                } catch (e248) {}"""
js=open(JS,encoding='utf-8').read()
if '_au248' in js:
    print('PATCH-248 ja aplicado. Nada foi alterado.');sys.exit(0)
n_email=len(re.findall(r'(?m)^[ \t]*emailAuth: [^\n]*\n', js))
print('A:',js.count(A1),'emailAuth gravacoes:',n_email)
if js.count(A1)!=1 or n_email!=14:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=re.sub(r'(?m)^[ \t]*emailAuth: [^\n]*\n','',js)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-248 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
