# PATCH-241: Presenca viva apos F5
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""                        if (_ok) {
                            setCurrentUser(nome);
                            setUserId(uid);"""
A2="""                        if (_ok) {
                            setCurrentUser(nome);
                            setUserId(uid);
                            try { if (typeof startSessionAlive === 'function') startSessionAlive(); } catch (eHb) {}"""
js=open(JS,encoding='utf-8').read()
if 'eHb)' in js:
    print('PATCH-241 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
open(JS,'w',encoding='utf-8').write(js.replace(A1,A2))
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-241 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines())+1)
