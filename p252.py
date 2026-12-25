# PATCH-252: Arena sem corrida + finaisArena dos dois
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      window._temporada=null;
      db.collection('config').doc('arena').get().then(function(d){
        var a=d.exists?(d.data()||{}):{};
        window._arenaTorcida={torcida1:a.torcida1||[],torcida2:a.torcida2||[]};
      }).catch(function(){});
      db.collection('config').doc('temporada').get().then(function(d){
        if(d.exists){window._temporada=d.data()||{};return null;}
        var agora=Date.now();
        var nova={numero:1,inicio:agora,fim:agora+90*86400000};
        return db.collection('config').doc('temporada').set(nova).then(function(){window._temporada=nova;});
      }).catch(function(){});
      db.collection('users').get().then(function(s){"""
A2="""      window._temporada=null;
      Promise.all([
        db.collection('config').doc('arena').get().then(function(d){
          var a=d.exists?(d.data()||{}):{};
          window._arenaTorcida={torcida1:a.torcida1||[],torcida2:a.torcida2||[]};
        }).catch(function(){}),
        db.collection('config').doc('temporada').get().then(function(d){
          if(d.exists){window._temporada=d.data()||{};return null;}
          var agora=Date.now();
          var nova={numero:1,inicio:agora,fim:agora+90*86400000};
          return db.collection('config').doc('temporada').set(nova).then(function(){window._temporada=nova;});
        }).catch(function(){}),
        db.collection('users').get()
      ]).then(function(_res252){ var s=_res252[2];"""
B1="""                    var _ehFinal=_ar.status!=='encerrada'&&_nomesFinal.indexOf(_jogadores[0])>=0&&_nomesFinal.indexOf(_jogadores[1])>=0&&_jogadores[winner]===currentUser;"""
B2="""                    var _ehFinal=_ar.status!=='encerrada'&&_nomesFinal.indexOf(_jogadores[0])>=0&&_nomesFinal.indexOf(_jogadores[1])>=0;"""
C1="""                      await db.collection('config').doc('arena').set({placar:_placar,campeao:_campeao,status:_campeao?'encerrada':_ar.status,placarSalas:_placarSalas},{merge:true});"""
C2="""                      if(_vencedorNome!==currentUser&&_campeao) await new Promise(function(r){setTimeout(r,2500);});
                      if(_vencedorNome===currentUser) await db.collection('config').doc('arena').set({placar:_placar,campeao:_campeao,status:_campeao?'encerrada':_ar.status,placarSalas:_placarSalas},{merge:true});"""
js=open(JS,encoding='utf-8').read()
if '_res252' in js:
    print('PATCH-252 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-252 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
