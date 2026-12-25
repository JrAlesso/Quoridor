# PATCH-114: Desafio pra jogador offline e barrado
# Quem desafia recebe "O jogador esta offline no momento." e
# nenhum convite e criado. Exige o patch-113.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      if(!window._desafioPendenteId&&typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já tem uma sala aberta ou está numa partida.');return;}
      window._desafiando=true;"""
A2="""      if(!window._desafioPendenteId&&typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já tem uma sala aberta ou está numa partida.');return;}
      var _alvoJog=(window._rankingJogadores||[]).filter(function(p){return p.n.toLowerCase()===alvo.toLowerCase();});
      if(_alvoJog.length&&!rankingOnline(_alvoJog[0])){avisoDesafio('O jogador está offline no momento.');return;}
      window._desafiando=true;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'O jogador está offline no momento.' in js:
    print('PATCH-114 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-114 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
