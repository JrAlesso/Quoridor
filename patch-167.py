# PATCH-167: Limpeza do online
# Remove variaveis da fila de matchmaking que nunca
# existiu. Exige o patch-166.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'filaUnsubscribe' not in js:
    print('PATCH-167 ja aplicado. Nada foi alterado.');sys.exit(0)
linhas=js.splitlines(True)
antes=len(linhas)
linhas=[l for l in linhas if 'filaUnsubscribe' not in l and 'jogadorNaFila' not in l]
print('Linhas removidas:',antes-len(linhas))
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=''.join(linhas)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-167 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
