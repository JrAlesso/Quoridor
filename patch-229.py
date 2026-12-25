# PATCH-229: Virada da temporada
# Final encerrada: nova temporada, ELO zera pra todos.
# Exige o patch-228.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          if(a.terceiro&&a.terceiro===currentUser&&a.tituloTerceiro){"""
A2="""          if(a.status==='encerrada'&&a.campeao){
            var _tAtual=window._temporada||{};
            if(_tAtual.numero===a.temporada){
              var _nova={numero:a.temporada+1,inicio:Date.now(),fim:Date.now()+90*86400000};
              db.collection('config').doc('temporada').set(_nova).then(function(){
                window._temporada=_nova;
                return db.collection('config').doc('arena').set({temporada:_nova.numero,finalista1:null,finalista2:null,terceiro:null,tituloTerceiro:null,campeao:null,status:'aguardando_fim',placar:[0,0],torcida1:[],torcida2:[],plateia:[]},{merge:true});
              }).then(function(){
                window.avisoJogo('🏟️ Temporada '+_nova.numero+' começou! ELO zerado pra todo mundo.');
              }).catch(function(){});
            }
          }
          (function(){
            var _stV=getStats();var _num=(window._temporada||{}).numero;
            if(_num&&_stV.temporadaAtual!==_num){
              var _primeira=_stV.temporadaAtual==null;
              _stV.temporadaAtual=_num;
              if(!_primeira)_stV.rankPoints=0;
              if(typeof saveStats==='function')saveStats(_stV);
            }
          })();
          if(a.terceiro&&a.terceiro===currentUser&&a.tituloTerceiro){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_stV.temporadaAtual' in js:
    print('PATCH-229 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-229 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
