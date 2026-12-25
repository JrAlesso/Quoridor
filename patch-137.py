# PATCH-137: Amigos online primeiro
# Lista ordena online no topo, depois nome. Pedidos
# recebidos e enviados por nome. Exige o patch-136.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""function outro(a){return a.de===meuUid?{uid:a.para,nome:a.paraNome}:{uid:a.de,nome:a.deNome};}"""
A2="""function outro(a){return a.de===meuUid?{uid:a.para,nome:a.paraNome}:{uid:a.de,nome:a.deNome};}
      function estaOnline(a){var o=outro(a);var jog=(window._rankingJogadores||[]).filter(function(p){return p.uid===o.uid;});return !!(jog.length&&rankingOnline(jog[0]));}
      function nomeDe(a){return String(outro(a).nome||'');}
      amigos.sort(function(x,y){var ox=estaOnline(x)?0:1,oy=estaOnline(y)?0:1;if(ox!==oy)return ox-oy;return nomeDe(x).localeCompare(nomeDe(y));});
      pedidos.sort(function(x,y){return nomeDe(x).localeCompare(nomeDe(y));});
      enviados.sort(function(x,y){return nomeDe(x).localeCompare(nomeDe(y));});"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function estaOnline(a){' in js:
    print('PATCH-137 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-137 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
