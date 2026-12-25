# PATCH-85: Correcao da auditoria Q10 - fechar a lista cancela desafio
# Quem desafiou esta livre no jogo; se ele abria a lista de salas
# e fechava, a sala do desafio era apagada em silencio e o aviso
# sumia da tela do desafiado. Agora fechar a lista com desafio
# pendente so fecha a lista, o desafio continua valendo. Fechar
# durante uma partida tambem nao desliga mais a conexao dela.
# Exige o patch-84.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      function fecharSalaOverlay() {
        var overlay = document.getElementById('sala-overlay');
        if (overlay) overlay.classList.remove('show');"""
A2="""      function fecharSalaOverlay() {
        var overlay = document.getElementById('sala-overlay');
        if (overlay) overlay.classList.remove('show');
        if (window._desafioPendenteId && typeof salaAtual !== 'undefined' && salaAtual === window._desafioPendenteId) return;"""
B1="""        if (typeof limparOnline === 'function') limparOnline();
      }

      var salaClose = document.getElementById('sala-close');"""
B2="""        if (!(typeof gameActive !== 'undefined' && gameActive) && typeof limparOnline === 'function') limparOnline();
      }

      var salaClose = document.getElementById('sala-close');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js:
    print('PATCH-85 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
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
print('PATCH-85 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
