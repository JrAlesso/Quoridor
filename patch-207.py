# PATCH-207: Plateia de 100 agendados
# Total 120 espectadores: 100 agendamento + 20 convidados.
# Exige o patch-206.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
trocas=[
 ("if(plateia.length>=20)","if(plateia.length>=100)"),
 ("'Plateia lotada: os 20 lugares já foram agendados.'","'Plateia lotada: os 100 lugares já foram agendados.'"),
 ("'✅ Presença agendada! Lugar '+(plateia.length)+'/20 da plateia é teu.'","'✅ Presença agendada! Lugar '+(plateia.length)+'/100 da plateia é teu.'"),
 ("São só 20 lugares!","São só 100 lugares!"),
 ("<b style=\"color:#f0e6d3\">20 jogadores</b> podem agendar","<b style=\"color:#f0e6d3\">100 jogadores</b> podem agendar"),
]
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'plateia.length>=100' in js:
    print('PATCH-207 ja aplicado. Nada foi alterado.');sys.exit(0)
for i,(a,b) in enumerate(trocas):
    print(chr(65+i)+':',js.count(a))
if not all(js.count(a)==1 for a,b in trocas):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for a,b in trocas:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-207 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
