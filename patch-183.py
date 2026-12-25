# PATCH-183: Sino conta notificacoes
# Bolinha = quantidade de avisos agrupados. Quantidade
# de mensagens fica dentro do aviso. Exige o patch-182.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.reduce(function(s,x){return s+(x.qtd||1);},0);"""
A2="""      function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.length;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A1 not in js and 'var grupos={};' in js:
    print('PATCH-183 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-183 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
