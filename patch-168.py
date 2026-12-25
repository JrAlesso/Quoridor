# PATCH-168: Linha duplicada no doMove
# Remove o else-if repetido (identico ao anterior, nunca
# executava). Nenhum comportamento muda. Exige o patch-167.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        else if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }
        else if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }
"""
A2="""        else if (typeof isOnlineMode !== 'undefined' && isOnlineMode && !euSouJogadorDaVez()) { G.sel = null; G.moves = []; }
"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if js.count(A1)==0 and js.count(A2)==1:
    print('PATCH-168 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-168 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
