# PATCH-103: Cosmeticos C2+C6+C9+C11
# Podio so anima se alguma skin do top 3 tiver efeito (antes
# redesenhava 60x por segundo a toa), patente de ELO negativo
# mostra a subdivisao certa, e o perfil ganha legenda das
# bolinhas e das conquistas. Exige o patch-102.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function animarSkinsPodio(){if(window.rankingPodioAnim)cancelAnimationFrame(window.rankingPodioAnim);function passo(){"""
A2="""    function animarSkinsPodio(){if(window.rankingPodioAnim)cancelAnimationFrame(window.rankingPodioAnim);var _c0=document.getElementById('ranking-podio');var _temEfeito=false;if(_c0&&typeof SKINS!='undefined'){var _cs=_c0.querySelectorAll('.ranking-skin-canvas');for(var _i=0;_i<_cs.length&&!_temEfeito;_i++){for(var _k=0;_k<SKINS.length;_k++){if(SKINS[_k].id===_cs[_i].getAttribute('data-skin')&&SKINS[_k].efeito)_temEfeito=true;}}}if(!_temEfeito){window.rankingPodioAnim=null;return;}function passo(){"""
B1="""    function obterPatente(points) {
      var acumulado = 0;"""
B2="""    function obterPatente(points) {
      points = Math.max(0, Number(points) || 0);
      var acumulado = 0;"""
C1="""{label:'Últimas partidas',value:ultimasBolinhas(o)}"""
C2="""{label:'Últimas partidas (antiga → recente)',value:ultimasBolinhas(o)}"""
D1="""{label:'🏅 Conquistas',value:b.length?b.join(' '):'Nenhuma ainda'}];}"""
D2="""{label:'🏅 Conquistas',value:b.length?b.join(' '):'Nenhuma ainda'},{label:'Legenda',value:'🌱1 ⭐10 🌟50 💫100 👑500 vitórias • 🔥5 🌋10 sequência • 🎮100 partidas • 🧱1000 paredes • 💎1125 🏆23225 ELO'}];}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_temEfeito' in js:
    print('PATCH-103 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-103 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
