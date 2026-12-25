# PATCH-174: Sino de notificacoes
# Sininho discreto com bolinha: mensagem nova e pedido
# de amizade. Toque leva pra tela certa. Exige o 173.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function acaoAmigos(ev){"""
A2="""    // SINO: avisos discretos no canto, sem nome.
    (function(){
      var sino=document.createElement('button');sino.id='sino-notif';sino.innerHTML='🔔<span id="sino-bolinha" style="display:none;position:absolute;top:-4px;right:-4px;background:#e53935;color:#fff;border-radius:50%;min-width:18px;height:18px;font-size:11px;font-weight:800;line-height:18px;text-align:center;padding:0 4px"></span>';
      sino.style.cssText='position:fixed;top:14px;right:14px;z-index:9998;width:42px;height:42px;border-radius:50%;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.92);font-size:19px;cursor:pointer;display:none';
      document.body.appendChild(sino);
      var ov=document.createElement('div');ov.id='notif-overlay';ov.style.cssText='position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,0.65);display:none;align-items:center;justify-content:center;padding:18px;box-sizing:border-box';
      ov.innerHTML='<div style="width:100%;max-width:380px;max-height:80vh;overflow:auto;background:#1a1410;border:2px solid rgba(212,163,115,0.55);border-radius:16px;padding:18px;color:#f0e6d3"><h2 style="margin:0 0 12px;font-size:19px">🔔 Avisos</h2><div id="notif-lista"></div><button id="notif-fechar" style="width:100%;margin-top:14px;padding:11px;border-radius:10px;border:1px solid rgba(212,163,115,0.5);background:transparent;color:#f0e6d3;font-weight:800;cursor:pointer">Fechar</button></div>';
      document.body.appendChild(ov);
      ov.addEventListener('click',function(e){if(e.target===ov)ov.style.display='none';});
      document.getElementById('notif-fechar').onclick=function(){ov.style.display='none';};
      window._notifs=[];
      function leitura(){try{return Number(localStorage.getItem('quoridor_notif_leitura_'+(currentUser||''))||0);}catch(e){return 0;}}
      function marcarLido(){try{localStorage.setItem('quoridor_notif_leitura_'+(currentUser||''),String(Date.now()));}catch(e){}window._notifs=window._notifs.filter(function(n){return n.tipo==='pedido';});desenharSino();}
      function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.length;b.style.display=n?'block':'none';b.textContent=n>9?'9+':n;}
      window._desenharSino=desenharSino;
      function buscar(){
        var meuUid=(typeof meuUidAmigos==='function')?meuUidAmigos():null;
        sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';
        if(!meuUid||!currentUser)return;
        db.collection('amizades').where('membros','array-contains',meuUid).get().then(function(s){
          var pedidos=[],amigos=[];
          s.forEach(function(d){var a=d.data()||{};a.id=d.id;if(a.status==='pendente'&&a.para===meuUid)pedidos.push(a);if(a.status==='aceita')amigos.push(a);});
          var desde=leitura()||(Date.now()-7*86400000);
          var promessas=amigos.map(function(a){
            var outroUid=a.de===meuUid?a.para:a.de;
            var outroNome=a.de===meuUid?a.paraNome:a.deNome;
            return db.collection('conversas').doc(a.id).collection('mensagens').orderBy('em','desc').limit(5).get().then(function(ms){
              var novas=[];
              ms.forEach(function(m){var v=m.data()||{};if(v.de!==meuUid&&v.em>desde)novas.push({tipo:'mensagem',uid:outroUid,nome:outroNome,texto:v.texto,em:v.em});});
              return novas;
            }).catch(function(){return [];});
          });
          Promise.all(promessas).then(function(listas){
            var msgs=[];listas.forEach(function(l){msgs=msgs.concat(l);});
            msgs.sort(function(x,y){return y.em-x.em;});
            window._notifs=msgs.slice(0,20).concat(pedidos.map(function(a){return {tipo:'pedido',nome:a.deNome};}));
            desenharSino();
          });
        }).catch(function(){});
      }
      setInterval(buscar,15000);setTimeout(buscar,2500);
      sino.onclick=function(){
        var lista=document.getElementById('notif-lista');
        if(!window._notifs.length){lista.innerHTML='<div style="color:#b8a99a;padding:8px">Nenhum aviso novo.</div>';}
        else lista.innerHTML=window._notifs.map(function(n,i){
          return '<button data-notif="'+i+'" style="display:block;width:100%;text-align:left;margin:0 0 8px;padding:12px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:rgba(255,255,255,0.04);color:#f0e6d3;cursor:pointer;font-size:15px">'+(n.tipo==='mensagem'?'💬 <b>'+escHtml(n.nome)+'</b>: '+escHtml(String(n.texto||'').slice(0,60)):'📩 <b>'+escHtml(n.nome)+'</b> quer ser seu amigo')+'</button>';
        }).join('');
        lista.querySelectorAll('[data-notif]').forEach(function(b){b.onclick=function(){
          var n=window._notifs[Number(b.getAttribute('data-notif'))];ov.style.display='none';
          if(!n)return;
          if(n.tipo==='mensagem'){marcarLido();abrirChatAmigo(n.uid,n.nome);}
          else{window._amigosAba='recebidos';openAmigos();}
        };});
        ov.style.display='flex';
      };
    })();
    function acaoAmigos(ev){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'sino-notif' in js:
    print('PATCH-174 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-174 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
