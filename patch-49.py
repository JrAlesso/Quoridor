# PATCH-49: corrige o patch-48 (cabecalho com total de jogadores)
# O patch-48 usou db.collection('users').count(), que nao existe na
# versao do Firebase do jogo (compat 10.7.1) e travava a lista.
# Aqui a contagem usa get() comum, dentro de try/catch para nunca
# travar a Classificacao. Exige o patch-48 aplicado.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""var sub=document.getElementById('ranking-subtitulo');if(sub)sub.textContent='Top 100';db.collection('users').count().get().then(function(c){var t=c.data().count;if(sub)sub.textContent='Top 100 • '+t+(t===1?' jogador':' jogadores');}).catch(function(){});"""
A2="""var sub=document.getElementById('ranking-subtitulo');if(sub)sub.textContent='Top 100';try{db.collection('users').get().then(function(c){var t=c.size;if(sub)sub.textContent='Top 100 • '+t+(t===1?' jogador':' jogadores');}).catch(function(){});}catch(e){}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js:
    print('PATCH-49 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-49 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
