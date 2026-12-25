# PATCH-237: Rodada 2 + W.O. zumbi
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1=", novoData.desconectado1, novoData.desconectado2, novoData.lastSeen1, novoData.lastSeen2]);"
A2=", novoData.desconectado1, novoData.desconectado2]);"
B1="""      if (G.over || (G.pos[0][0] === 0) || (G.pos[1][0] === 8)) {"""
B2="""      if (!(G.over || (G.pos[0][0] === 0) || (G.pos[1][0] === 8))) update.vencedorRodada = null;
      if (G.over || (G.pos[0][0] === 0) || (G.pos[1][0] === 8)) {"""
C1="""      if (window._hbInterval) { clearInterval(window._hbInterval); window._hbInterval = null; }"""
C2="""      if (window._hbInterval) { clearInterval(window._hbInterval); window._hbInterval = null; }
      if (window._woInterval) { clearInterval(window._woInterval); window._woInterval = null; }
      window._quedaHandler = null; window._ultimoSnapshotSala = null;
      window._assinaturaSala = null; window._rodadaVista = null;"""
js=open(JS,encoding='utf-8').read()
if 'update.vencedorRodada = null' in js:
    print('PATCH-237 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-237 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
