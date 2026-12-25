# PATCH-251: Timeout desistir + timer IA
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""            setTimeout(function(){
              document.getElementById('win-overlay').classList.remove('show');
              document.getElementById('btn-close-win').style.display = 'none';
              window._desistindo250 = false;
              goToLobby();
            }, 3500);"""
A2="""            var _gerDes251 = window._geracaoPartida || 0;
            setTimeout(function(){
              window._desistindo250 = false;
              if (_gerDes251 !== (window._geracaoPartida || 0) || (gameActive && !G.over)) return;
              document.getElementById('win-overlay').classList.remove('show');
              document.getElementById('btn-close-win').style.display = 'none';
              goToLobby();
            }, 3500);"""
B1="""          setTimeout(function() {
            document.getElementById('win-overlay').classList.remove('show');
            document.getElementById('btn-close-win').style.display = 'none';
            window._desistindo250 = false;
            if (typeof limparOnline === 'function') limparOnline();
            if (typeof goToLobby === 'function') goToLobby();
          }, 3500);"""
B2="""          var _gerDes251b = window._geracaoPartida || 0;
          setTimeout(function() {
            window._desistindo250 = false;
            if (_gerDes251b !== (window._geracaoPartida || 0) || (gameActive && !G.over)) return;
            document.getElementById('win-overlay').classList.remove('show');
            document.getElementById('btn-close-win').style.display = 'none';
            if (typeof limparOnline === 'function') limparOnline();
            if (typeof goToLobby === 'function') goToLobby();
          }, 3500);"""
C1="""      timerInterval = setInterval(function() {
        currentTime--;"""
C2="""      timerInterval = setInterval(function() {
        if (G.vsIA && G.turn === 1) return;
        if (window._paredePendente) return;
        currentTime--;"""
js=open(JS,encoding='utf-8').read()
if '_gerDes251' in js:
    print('PATCH-251 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-251 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
