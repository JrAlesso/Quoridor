# PATCH-162: Salas fantasmas se apagam
# Sala esperando sem sinal do criador ha 5min e apagada
# ao abrir a lista. Exige o patch-161.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""            if (data.lastSeen1 && Date.now() - data.lastSeen1 > 120000) return;"""
A2="""            if (data.lastSeen1 && Date.now() - data.lastSeen1 > 300000 && !data.desafioPara) { db.collection('salas').doc(doc.id).delete().catch(function(){}); return; }
            if (data.lastSeen1 && Date.now() - data.lastSeen1 > 120000) return;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '300000 && !data.desafioPara' in js:
    print('PATCH-162 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: o ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-162 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
