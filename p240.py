# PATCH-240: IA apos sair + parede fantasma
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function resetAllGameState() {
      stopTimer();"""
A2="""    function resetAllGameState() {
      window._geracaoPartida = (window._geracaoPartida || 0) + 1;
      window._paredePendente = null;
      if (typeof esconderBotaoDesfazerParede === 'function') esconderBotaoDesfazerParede();
      stopTimer();"""
B1="""        setIAThinking(true);
        setTimeout(function () {"""
B2="""        var _gerIA = window._geracaoPartida || 0;
        setIAThinking(true);
        setTimeout(function () {"""
C1="""            _enviarParaWorker(G.pos, G.pH, G.pV, [G.walls[0], G.walls[1]], 1, function (acao) {
                if (!acao) {"""
C2="""            _enviarParaWorker(G.pos, G.pH, G.pV, [G.walls[0], G.walls[1]], 1, function (acao) {
                if (_gerIA !== (window._geracaoPartida || 0) || !G.vsIA || G.turn !== 1 || G.over || !gameActive || matchFinished) { setIAThinking(false); return; }
                if (!acao) {"""
js=open(JS,encoding='utf-8').read()
if '_geracaoPartida' in js:
    print('PATCH-240 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
for n,a,b in pares: print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares: js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    shutil.copy2(JS+'.bak_'+ts,JS);print('ERRO sintaxe, restaurado');sys.exit(1)
print('PATCH-240 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
