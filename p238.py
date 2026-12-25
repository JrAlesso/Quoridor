# PATCH-238: Serie fantasma + reconexao longa
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          db.collection('salas').doc(salaAtual).update(upd).catch(function(){});"""
A2="""          db.collection('salas').doc(salaAtual).update(upd).catch(function(){});
          if (typeof salvarPartidaOnline === 'function') salvarPartidaOnline(salaAtual, nomeJogador, G.meuIndice);"""
B1="""        if (novoData.status === 'finalizada') {
          limparPartidaSalva(nomeJogador);"""
B2="""        if (novoData.status === 'finalizada') {
          window._serieEncerrada = true;
          limparPartidaSalva(nomeJogador);"""
C1="""        if (currentRound >= config.rounds || scores[0] >= needed || scores[1] >= needed) {"""
C2="""        if (window._serieEncerrada || currentRound >= config.rounds || scores[0] >= needed || scores[1] >= needed) {
          window._serieEncerrada = false;"""
js=open(JS,encoding='utf-8').read()
if '_serieEncerrada' in js:
    print('PATCH-238 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-238 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
