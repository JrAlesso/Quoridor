# PATCH-158: Validar estado online
# Posicao fora do tabuleiro, parede duplicada/fora,
# turno e placar invalidos nao quebram o outro lado.
# Exige o patch-157.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function aplicarEstadoSala(data) {
      if (!data) return;"""
A2="""    function aplicarEstadoSala(data) {
      if (!data) return;
      // TRAVA: estado invalido vindo da sala e saneado antes
      // de tocar no tabuleiro.
      if (Array.isArray(data.posicoes)) data.posicoes = data.posicoes.map(function(p) {
        var r = (p && typeof p.r === 'number') ? p.r : (Array.isArray(p) ? p[0] : 8);
        var c = (p && typeof p.c === 'number') ? p.c : (Array.isArray(p) ? p[1] : 4);
        return { r: Math.max(0, Math.min(8, Math.round(r) || 0)), c: Math.max(0, Math.min(8, Math.round(c) || 0)) };
      });
      ['paredesH','paredesV'].forEach(function(campo) {
        if (!Array.isArray(data[campo])) { data[campo] = []; return; }
        var vistas = {};
        data[campo] = data[campo].filter(function(w) {
          var r = (w && typeof w.r === 'number') ? w.r : (Array.isArray(w) ? w[0] : -1);
          var c = (w && typeof w.c === 'number') ? w.c : (Array.isArray(w) ? w[1] : -1);
          if (r < 0 || r > 7 || c < 0 || c > 7) return false;
          var chave = r + ',' + c;
          if (vistas[chave]) return false;
          vistas[chave] = true;
          return true;
        }).slice(0, 20);
      });
      if (data.turno !== 0 && data.turno !== 1) data.turno = 0;
      if (Array.isArray(data.placar)) data.placar = data.placar.map(function(v) { return Math.max(0, Math.min(99, Math.round(Number(v) || 0))); });
      if (Array.isArray(data.paredesRestantes)) data.paredesRestantes = data.paredesRestantes.map(function(v) { return Math.max(0, Math.min(10, Math.round(Number(v) || 0))); });"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'TRAVA: estado invalido' in js:
    print('PATCH-158 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-158 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
