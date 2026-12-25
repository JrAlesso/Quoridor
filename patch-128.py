# PATCH-128: Parede pendente nao some na sincronizacao
# Durante os 3s de desfazer, uma atualizacao da sala
# sobrescrevia o tabuleiro com o estado antigo e a parede
# sumia, passando a vez sem ela. Agora aplicarEstadoSala
# preserva a parede pendente. Exige o patch-126.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      var pw = paredesFirestoreParaLocal(data.paredesH, data.paredesV);
      G.pH = pw.pH; G.pV = pw.pV; G.wallOwnerH = pw.owH; G.wallOwnerV = pw.owV;
      G.walls = data.paredesRestantes ? data.paredesRestantes.slice() : [10,10];"""
A2="""      var pw = paredesFirestoreParaLocal(data.paredesH, data.paredesV);
      G.pH = pw.pH; G.pV = pw.pV; G.wallOwnerH = pw.owH; G.wallOwnerV = pw.owV;
      G.walls = data.paredesRestantes ? data.paredesRestantes.slice() : [10,10];
      // PAREDE PENDENTE: nos 3s de desfazer ela ainda nao foi
      // enviada; uma atualizacao da sala nao pode apaga-la.
      if (window._paredePendente) {
        var _pend = window._paredePendente;
        var _listaPend = _pend.ori === 'H' ? G.pH : G.pV;
        var _jaTem = _listaPend.some(function(w){ return w[0] === _pend.r && w[1] === _pend.c; });
        if (!_jaTem) {
          _listaPend.push([_pend.r, _pend.c]);
          if (_pend.ori === 'H') G.wallOwnerH.push(_pend.turno); else G.wallOwnerV.push(_pend.turno);
          if (G.walls[_pend.turno] > 0) G.walls[_pend.turno]--;
        }
      }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'PAREDE PENDENTE: nos 3s' in js:
    print('PATCH-128 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-128 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
