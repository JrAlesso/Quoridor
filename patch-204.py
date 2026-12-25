# PATCH-204: Convidar amigos pra final
# Finalista escolhe ate 10 amigos pra arquibancada dele.
# Exige o patch-203.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        corpo.querySelectorAll('[data-torcer]').forEach(function(btn){"""
A2="""        if(souFinalista){
          var minhaTorcida=currentUser===f1.n?'torcida1':'torcida2';
          var btnConvidar=document.createElement('button');
          btnConvidar.textContent='🎟️ Convidar amigos pra final ('+((torcida[minhaTorcida]||[]).length)+'/10)';
          btnConvidar.style.cssText='width:100%;margin-top:12px;background:rgba(255,215,0,0.12);border:1px solid #d4a373;color:#ffd700;border-radius:12px;padding:13px;font-weight:bold;font-size:15px;cursor:pointer';
          btnConvidar.onclick=function(){
            var meuUid=(typeof meuUidAmigos==='function')?meuUidAmigos():null;
            if(!meuUid){window.avisoJogo('Entre na sua conta.');return;}
            db.collection('amizades').where('membros','array-contains',meuUid).get().then(function(s){
              var amigos=[];
              s.forEach(function(d){var a=d.data()||{};if(a.status==='aceita')amigos.push(a.de===meuUid?a.paraNome:a.deNome);});
              if(!amigos.length){window.avisoJogo('Você ainda não tem amigos pra convidar.');return;}
              var lista=document.createElement('div');
              lista.style.cssText='margin-top:12px';
              lista.innerHTML='<div style="color:#b8a99a;font-size:13px;margin-bottom:8px">Toca num amigo pra convidar ou tirar da arquibancada:</div>'+amigos.map(function(nome){
                var dentro=(torcida[minhaTorcida]||[]).indexOf(nome)>=0;
                return '<button data-convidar="'+escHtml(nome)+'" style="display:block;width:100%;text-align:left;margin-bottom:8px;padding:12px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:'+(dentro?'rgba(76,175,80,0.18)':'rgba(255,255,255,0.04)')+';color:#f0e6d3;cursor:pointer;font-size:15px">'+(dentro?'✅ ':'🎟️ ')+escHtml(nome)+'</button>';
              }).join('');
              corpo.appendChild(lista);
              lista.querySelectorAll('[data-convidar]').forEach(function(b){
                b.onclick=function(){
                  var nome=b.getAttribute('data-convidar');
                  db.collection('config').doc('arena').get().then(function(d){
                    var a=d.exists?(d.data()||{}):{};
                    var atual=(a[minhaTorcida]||[]).slice();
                    if(atual.indexOf(nome)>=0)atual=atual.filter(function(n){return n!==nome;});
                    else{
                      if(atual.length>=10){window.avisoJogo('Arquibancada cheia: máximo de 10 convidados.');return;}
                      atual.push(nome);
                    }
                    var dados={};dados[minhaTorcida]=atual;
                    return db.collection('config').doc('arena').set(dados,{merge:true}).then(function(){
                      window._arenaTorcida=window._arenaTorcida||{torcida1:[],torcida2:[]};
                      window._arenaTorcida[minhaTorcida]=atual;
                      abrirArena();
                    });
                  }).catch(function(){window.avisoJogo('Não foi possível convidar.');});
                };
              });
            }).catch(function(){window.avisoJogo('Não foi possível carregar seus amigos.');});
          };
          corpo.appendChild(btnConvidar);
        }
        corpo.querySelectorAll('[data-torcer]').forEach(function(btn){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Convidar amigos pra final' in js:
    print('PATCH-204 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-204 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
