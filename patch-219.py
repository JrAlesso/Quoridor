# PATCH-219: Conquistas so da Arena
# Pra quem disputa final, nao genericas.
# Exige o patch-218.
import sys,shutil,subprocess,datetime,os,re
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Venceu 10 finais' in js:
    print('PATCH-219 ja aplicado. Nada foi alterado.');sys.exit(0)
m=re.search(r"      var trofeus=\[.*?\n      \];",js,re.S)
print('A:',1 if m else 0)
if not m:
    print('ERRO: o ponto nao bateu. Nada foi alterado.');sys.exit(1)
novo="""      var finaisVencidas=Array.isArray(s.trofeusArena)?s.trofeusArena.length:0;
      var finaisDisputadas=s.finaisArena||finaisVencidas;
      var trofeus=[
        ['🏟️','Estreante da Arena','Dispute 1 final da Arena',finaisDisputadas>=1,finaisDisputadas+'/1'],
        ['🏆','Campeão','Vença 1 final da Arena',finaisVencidas>=1,finaisVencidas+'/1'],
        ['🥉','Tricampeão','Vença 3 finais da Arena',finaisVencidas>=3,finaisVencidas+'/3'],
        ['🥈','Pentacampeão','Vença 5 finais da Arena',finaisVencidas>=5,finaisVencidas+'/5'],
        ['🥇','Lenda da Arena','Vença 10 finais da Arena',finaisVencidas>=10,finaisVencidas+'/10'],
        ['👑','Rei da Arena','Vença 20 finais da Arena',finaisVencidas>=20,finaisVencidas+'/20'],
        ['⚔️','Gladiador','Dispute 5 finais da Arena',finaisDisputadas>=5,finaisDisputadas+'/5'],
        ['🔥','Veterano da Arena','Dispute 10 finais da Arena',finaisDisputadas>=10,finaisDisputadas+'/10']
      ];"""
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js[:m.start()]+novo+js[m.end():]
js=js.replace("🎖️ Conquistas","🎖️ Conquistas da Arena")
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-219 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
