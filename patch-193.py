# PATCH-193: Destravar som no primeiro toque
# Navegador bloqueia audio ate o usuario tocar na tela.
# Exige o patch-192.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      function tocarNotif(){"""
A2="""      function destravarSom(){
        try{
          var AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
          window._notifAudio=window._notifAudio||new AC();
          if(window._notifAudio.state==='suspended')window._notifAudio.resume();
        }catch(e){}
      }
      document.addEventListener('pointerdown',destravarSom);
      document.addEventListener('touchstart',destravarSom);
      document.addEventListener('click',destravarSom);
      function tocarNotif(){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'destravarSom' in js:
    print('PATCH-193 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-193 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
