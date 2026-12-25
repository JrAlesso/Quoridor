# PATCH-148: Nome atual do amigo na lista
# Lista usa o nome atual do jogador, nao o gravado no
# dia do pedido. Exige o patch-147.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""function linha(a,tipo){var o=outro(a);var jog=(window._rankingJogadores||[]).filter(function(p){return p.uid===o.uid;});"""
A2="""function linha(a,tipo){var o=outro(a);var jog=(window._rankingJogadores||[]).filter(function(p){return p.uid===o.uid;});if(jog.length&&jog[0].n)o.nome=jog[0].n;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'if(jog.length&&jog[0].n)o.nome=jog[0].n;' in js:
    print('PATCH-148 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-148 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
