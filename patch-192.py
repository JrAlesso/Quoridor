# PATCH-192: Som e vibracao nas notificacoes
# Som curto + vibracao so em mensagem nova de amigo.
# Silenciado e chat aberto nao tocam (ja fora da lista).
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      function desenharSino(){"""
A2="""      function tocarNotif(){
        try{if(navigator.vibrate)navigator.vibrate(80);}catch(e){}
        try{
          var AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
          window._notifAudio=window._notifAudio||new AC();
          var ctx=window._notifAudio;if(ctx.state==='suspended')ctx.resume();
          var o=ctx.createOscillator(),g=ctx.createGain();
          o.type='sine';o.frequency.value=880;
          g.gain.setValueAtTime(0.12,ctx.currentTime);
          g.gain.exponentialRampToValueAtTime(0.001,ctx.currentTime+0.25);
          o.connect(g);g.connect(ctx.destination);
          o.start();o.stop(ctx.currentTime+0.25);
        }catch(e){}
      }
      function desenharSino(){"""
B1="""            window._notifs=Object.keys(grupos).map(function(k){return grupos[k];}).sort(function(x,y){return y.em-x.em;});
            desenharSino();"""
B2="""            window._notifs=Object.keys(grupos).map(function(k){return grupos[k];}).sort(function(x,y){return y.em-x.em;});
            var _maiorEm=window._notifs.length?window._notifs[0].em:0;
            if(window._notifUltimoEm&&_maiorEm>window._notifUltimoEm)tocarNotif();
            if(_maiorEm)window._notifUltimoEm=Math.max(window._notifUltimoEm||0,_maiorEm);
            desenharSino();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'tocarNotif' in js:
    print('PATCH-192 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-192 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
