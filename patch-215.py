# PATCH-215: Torcer so convidado
# E so pelo finalista que convidou.
# Exige o patch-214.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""            db.collection('config').doc('arena').get().then(function(d){
              var a=d.exists?(d.data()||{}):{};
              var lista=(a[qual]||[]).slice(),listaOutro=(a[outro]||[]).slice();
              if(lista.indexOf(currentUser)>=0){lista=lista.filter(function(n){return n!==currentUser;});}
              else{
                if(lista.length>=10){window.avisoJogo('Torcida cheia: máximo de 10 por player.');return;}
                listaOutro=listaOutro.filter(function(n){return n!==currentUser;});
                lista.push(currentUser);
              }
              var dados={};dados[qual]=lista;dados[outro]=listaOutro;
              return db.collection('config').doc('arena').set(dados,{merge:true}).then(function(){
                window._arenaTorcida={torcida1:qual==='torcida1'?lista:listaOutro,torcida2:qual==='torcida2'?lista:listaOutro};
                abrirArena();
              });
            }).catch(function(){window.avisoJogo('Não foi possível entrar na torcida.');});"""
A2="""            db.collection('config').doc('arena').get().then(function(d){
              var a=d.exists?(d.data()||{}):{};
              var lista=(a[qual]||[]),listaOutro=(a[outro]||[]);
              if(lista.indexOf(currentUser)>=0){window.avisoJogo('📣 Você já está torcendo por ele! Teu lugar na arquibancada está garantido.');return;}
              if(listaOutro.indexOf(currentUser)>=0){window.avisoJogo('🚫 Você foi convidado pelo outro finalista. Só pode torcer por quem te convidou.');return;}
              window.avisoJogo('🚫 Só convidados dos finalistas podem torcer na arquibancada. Agenda um lugar na plateia pra assistir!');
            }).catch(function(){window.avisoJogo('Não foi possível conferir a torcida.');});"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Só convidados dos finalistas podem torcer' in js:
    print('PATCH-215 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-215 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
