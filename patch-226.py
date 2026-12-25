# PATCH-226: Campeao recebe trofeu
# Final melhor de 3: placar na config, trofeu no perfil.
# Exige o patch-225.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""                if (stats.history.length > 100) stats.history.pop();
                saveStats(stats);"""
A2="""                if (stats.history.length > 100) stats.history.pop();
                try{
                  var _arenaDoc=await db.collection('config').doc('arena').get();
                  if(_arenaDoc.exists){
                    var _ar=_arenaDoc.data()||{};
                    var _nomesFinal=[_ar.finalista1,_ar.finalista2];
                    var _jogadores=[G.p1Name,G.p2Name];
                    var _ehFinal=_ar.status!=='encerrada'&&_nomesFinal.indexOf(_jogadores[0])>=0&&_nomesFinal.indexOf(_jogadores[1])>=0;
                    if(_ehFinal){
                      var _vencedorNome=_jogadores[winner];
                      var _idx=_nomesFinal.indexOf(_vencedorNome);
                      var _placar=Array.isArray(_ar.placar)?_ar.placar.slice():[0,0];
                      _placar[_idx]=(_placar[_idx]||0)+1;
                      var _campeao=_placar[_idx]>=2?_vencedorNome:null;
                      await db.collection('config').doc('arena').set({placar:_placar,campeao:_campeao,status:_campeao?'encerrada':_ar.status},{merge:true});
                      if(_campeao){
                        stats.finaisArena=(stats.finaisArena||0)+1;
                        if(_campeao===currentUser){
                          if(!Array.isArray(stats.trofeusArena))stats.trofeusArena=[];
                          if(stats.trofeusArena.indexOf(_ar.temporada)<0)stats.trofeusArena.push(_ar.temporada);
                        }
                      }
                    }
                  }
                }catch(eArena){}
                saveStats(stats);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'stats.trofeusArena.push(_ar.temporada)' in js:
    print('PATCH-226 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-226 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
