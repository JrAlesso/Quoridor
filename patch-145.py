# PATCH-145: Presenca leve
# Listener de jogadores so com Classificacao ou Amigos
# abertos, e redesenha so quando algo visivel muda.
# Abrir a tela busca o estado atual, sem delay.
# Exige o patch-144.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""window.rankingTempoRealOff=db.collection('users').onSnapshot(function(snap){window._rankingJogadores=coletarJogadoresRanking(snap);clearTimeout(window.rankingTempoRealTimer);"""
A2="""window.rankingTempoRealOff=db.collection('users').onSnapshot(function(snap){window._rankingJogadores=coletarJogadoresRanking(snap);var _sig=window._rankingJogadores.map(function(p){return p.n+'|'+p.e+'|'+p.v+'|'+(rankingOnline(p)?1:0);}).join(';');if(_sig===window._rankingSig)return;window._rankingSig=_sig;clearTimeout(window.rankingTempoRealTimer);"""
B1="""    function openRanking(){"""
B2="""    function desligarPresencaSeFechado(){var ov=document.getElementById('ranking-overlay'),oa=document.getElementById('amigos-overlay');if(ov&&ov.classList.contains('show'))return;if(oa&&oa.classList.contains('show'))return;clearTimeout(window.rankingTempoRealTimer);if(window.rankingTempoRealOff){try{window.rankingTempoRealOff();}catch(e){}window.rankingTempoRealOff=null;}window._rankingSig=null;}
    function openRanking(){"""
C1="""function closeAmigos(){var ov=document.getElementById('amigos-overlay');if(ov)ov.classList.remove('show');"""
C2="""function closeAmigos(){var ov=document.getElementById('amigos-overlay');if(ov)ov.classList.remove('show');desligarPresencaSeFechado();"""
D1="""document.getElementById('ranking-overlay').classList.remove('show');window.rankingBusca='';"""
D2="""document.getElementById('ranking-overlay').classList.remove('show');desligarPresencaSeFechado();window.rankingBusca='';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function desligarPresencaSeFechado(){' in js:
    print('PATCH-145 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
ck=[(n,js.count(a)) for n,a,b in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-145 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
