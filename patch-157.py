# PATCH-157: Versao nas jogadas
# Envio em transacao conferindo a versao da sala:
# escrita velha nao apaga jogada nova. Exige o patch-156.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function aplicarEstadoSala(data) {
      if (!data) return;"""
A2="""    function aplicarEstadoSala(data) {
      if (!data) return;
      if (typeof data.versao === 'number') window._versaoSala = data.versao;"""
B1="""      salaRef.update(update).catch(function(err) {
        console.error('Erro ao enviar jogada:', err);
        if (typeof st === 'function') st('Erro de sincronização. Tente de novo.');
      });"""
B2="""      var _versaoEsperada = (typeof window._versaoSala === 'number') ? window._versaoSala : 0;
      update.versao = _versaoEsperada + 1;
      db.runTransaction(function(tx) {
        return tx.get(salaRef).then(function(doc) {
          if (!doc.exists) return;
          var _atual = doc.data() || {};
          var _vAtual = (typeof _atual.versao === 'number') ? _atual.versao : 0;
          if (_vAtual > _versaoEsperada) {
            // Estado velho: nao sobrescreve. Aplica o fresco.
            window._versaoSala = _vAtual;
            aplicarEstadoSala(_atual);
            return;
          }
          tx.update(salaRef, update);
          window._versaoSala = update.versao;
        });
      }).catch(function(err) {
        console.error('Erro ao enviar jogada:', err);
        if (typeof st === 'function') st('Erro de sincronização. Tente de novo.');
      });"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'update.versao = _versaoEsperada + 1;' in js:
    print('PATCH-157 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-157 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
