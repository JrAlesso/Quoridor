# PATCH-198: Card Arena no menu
# Card novo depois de Trofeus + tela da Arena com os
# finalistas atuais da Classificacao. Exige o 197.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    document.getElementById('btn-trofeus').style.opacity='1';"""
A2="""    document.getElementById('btn-trofeus').style.opacity='1';
    (function(){
      var ref=document.getElementById('btn-trofeus');
      if(ref&&!document.getElementById('btn-arena')){
        var card=document.createElement('div');
        card.className='modo-btn';card.id='btn-arena';
        card.innerHTML='<span class="icon">🏟️</span><div class="info"><div class="title">Arena</div></div><span class="arrow"></span>';
        ref.parentNode.insertBefore(card,ref.nextSibling);
        card.addEventListener('click',function(){abrirArena();});
      }
    })();
    function abrirArena(){
      var ov=document.getElementById('arena-overlay');
      if(!ov){
        ov=document.createElement('div');ov.id='arena-overlay';
        ov.style.cssText='position:fixed;inset:0;background:rgba(0,0,0,0.8);display:none;align-items:center;justify-content:center;z-index:9998;padding:16px;box-sizing:border-box';
        ov.innerHTML='<div style="background:#1a1410;border:1px solid #d4a373;border-radius:16px;max-width:420px;width:100%;max-height:85vh;display:flex;flex-direction:column;padding:18px;box-sizing:border-box"><div style="display:flex;align-items:center;justify-content:space-between"><div style="color:#ffd700;font-weight:bold;font-size:18px">🏟️ Arena</div><button id="arena-fechar" style="background:none;border:none;color:#f0e6d3;font-size:20px;cursor:pointer">✕</button></div><div id="arena-corpo" style="overflow-y:auto;color:#f0e6d3"></div></div>';
        document.body.appendChild(ov);
        document.getElementById('arena-fechar').onclick=function(){ov.style.display='none';};
        ov.addEventListener('click',function(e){if(e.target===ov)ov.style.display='none';});
      }
      var corpo=document.getElementById('arena-corpo');
      corpo.innerHTML='<div style="color:#b8a99a;padding:12px;text-align:center">Carregando finalistas...</div>';
      ov.style.display='flex';
      db.collection('users').get().then(function(s){
        var lista=[];
        s.forEach(function(d){var u=d.data()||{};var st=u.stats||{};if(u.username)lista.push({n:u.username,e:st.rankPoints||0,v:st.wins||0});});
        lista.sort(function(a,b){return (b.e-a.e)||(b.v-a.v)||a.n.localeCompare(b.n);});
        var f1=lista[0],f2=lista[1],terceiro=lista[2];
        function lado(f,medalha){return '<div style="flex:1;text-align:center;background:rgba(255,215,0,0.07);border:1px solid rgba(255,215,0,0.4);border-radius:14px;padding:14px 8px"><div style="font-size:30px">'+medalha+'</div><div style="font-weight:bold;font-size:16px;margin-top:4px">'+(f?escHtml(f.n):'—')+'</div><div style="color:#ffd700;font-size:13px">'+(f?Math.round(f.e)+' ELO':'')+'</div><div style="color:#b8a99a;font-size:11px;margin-top:6px">👥 torcida 0/10</div></div>';}
        corpo.innerHTML=
          '<div style="color:#b8a99a;font-size:13px;text-align:center;margin:6px 0 14px">Final da temporada: os 2 primeiros da Classificação batalham pelo troféu, melhor de 3, com torcida ao vivo.</div>'+
          '<div style="display:flex;gap:10px;align-items:stretch">'+lado(f1,'🥇')+'<div style="align-self:center;color:#ffd700;font-weight:bold;font-size:18px">×</div>'+lado(f2,'🥈')+'</div>'+
          (terceiro?'<div style="text-align:center;color:#b8a99a;font-size:13px;margin-top:14px">🥉 '+escHtml(terceiro.n)+' — título único do 3º lugar</div>':'')+
          '<div style="text-align:center;color:#b8a99a;font-size:12px;margin-top:16px">⏳ Aguardando o fim da temporada. O horário da final é combinado pelos dois finalistas.</div>';
      }).catch(function(){corpo.innerHTML='<div style="color:#b8a99a;padding:12px;text-align:center">Não foi possível carregar a Arena.</div>';});
    }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'abrirArena' in js:
    print('PATCH-198 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-198 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
