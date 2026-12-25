# PATCH-94: Correcao da auditoria Q11 - perfil lento sobrescreve
# Tocar num jogador, fechar e tocar em outro: se o primeiro
# perfil demorava pra carregar, ele sobrescrevia o segundo,
# inclusive o botao Desafiar da pessoa errada. Agora cada
# abertura tem um numero e so a mais recente pode desenhar na
# tela. De quebra, o perfil sempre abre no topo.
# Exige o patch-93.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function openInspectRanking(nome){var content=document.getElementById('inspect-content');function render(arr,comDesafio){content.innerHTML='';"""
A2="""    function openInspectRanking(nome){var geracao=window._inspectGeracao=(window._inspectGeracao||0)+1;var content=document.getElementById('inspect-content');function render(arr,comDesafio){if(geracao!==window._inspectGeracao)return;content.innerHTML='';content.scrollTop=0;"""
B1="""    function openInspect(playerIndex, viewer) {
      var content = document.getElementById('inspect-content');
      content.innerHTML = '';"""
B2="""    function openInspect(playerIndex, viewer) {
      window._inspectGeracao = (window._inspectGeracao || 0) + 1;
      var content = document.getElementById('inspect-content');
      content.innerHTML = '';
      content.scrollTop = 0;"""
C1="""    function closeInspect() {
      document.getElementById('inspect-overlay').classList.remove('show');"""
C2="""    function closeInspect() {
      window._inspectGeracao = (window._inspectGeracao || 0) + 1;
      document.getElementById('inspect-overlay').classList.remove('show');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_inspectGeracao' in js:
    print('PATCH-94 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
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
print('PATCH-94 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
