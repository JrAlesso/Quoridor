# PATCH-201: Torcida da Arena
# Escolher lado, maximo 10 por player, guardado no banco.
# Exige o patch-200.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        function lado(f,medalha){return '<div style="flex:1;text-align:center;background:rgba(255,215,0,0.07);border:1px solid rgba(255,215,0,0.4);border-radius:14px;padding:14px 8px"><div style="font-size:30px">'+medalha+'</div><div style="font-weight:bold;font-size:16px;margin-top:4px">'+(f?escHtml(f.n):'—')+'</div><div style="color:#ffd700;font-size:13px">'+(f?Math.round(f.e)+' ELO':'')+'</div><div style="color:#b8a99a;font-size:11px;margin-top:6px">👥 torcida 0/10</div></div>';}"""
A2="""        var torcida=window._arenaTorcida||{torcida1:[],torcida2:[]};
        function lado(f,medalha,qual){
          var lista=torcida[qual]||[];
          var euTorcendo=typeof currentUser!=='undefined'&&currentUser&&lista.indexOf(currentUser)>=0;
          return '<div style="flex:1;text-align:center;background:rgba(255,215,0,0.07);border:1px solid rgba(255,215,0,0.4);border-radius:14px;padding:14px 8px"><div style="font-size:30px">'+medalha+'</div><div style="font-weight:bold;font-size:16px;margin-top:4px">'+(f?escHtml(f.n):'—')+'</div><div style="color:#ffd700;font-size:13px">'+(f?Math.round(f.e)+' ELO':'')+'</div><div style="color:#b8a99a;font-size:11px;margin-top:6px">👥 torcida '+lista.length+'/10</div>'+(f?'<button data-torcer="'+qual+'" style="margin-top:8px;background:'+(euTorcendo?'#4caf50':'#ffd700')+';border:none;color:#1a1410;border-radius:10px;padding:8px 12px;font-weight:bold;cursor:pointer">'+(euTorcendo?'✅ Torcendo':'📣 Torcer')+'</button>':'')+'</div>';
        }"""
B1="""          '<div style="display:flex;gap:10px;align-items:stretch">'+lado(f1,'🥇')+'<div style="align-self:center;color:#ffd700;font-weight:bold;font-size:18px">×</div>'+lado(f2,'🥈')+'</div>'+"""
B2="""          '<div style="display:flex;gap:10px;align-items:stretch">'+lado(f1,'🥇','torcida1')+'<div style="align-self:center;color:#ffd700;font-weight:bold;font-size:18px">×</div>'+lado(f2,'🥈','torcida2')+'</div>'+"""
C1="""      }).catch(function(){corpo.innerHTML='<div style="color:#b8a99a;padding:12px;text-align:center">Não foi possível carregar a Arena.</div>';});"""
C2="""        corpo.querySelectorAll('[data-torcer]').forEach(function(btn){
          btn.onclick=function(){
            if(typeof currentUser==='undefined'||!currentUser){window.avisoJogo('Entre na sua conta pra torcer.');return;}
            var qual=btn.getAttribute('data-torcer');
            var outro=qual==='torcida1'?'torcida2':'torcida1';
            db.collection('config').doc('arena').get().then(function(d){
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
            }).catch(function(){window.avisoJogo('Não foi possível entrar na torcida.');});
          };
        });
      }).catch(function(){corpo.innerHTML='<div style="color:#b8a99a;padding:12px;text-align:center">Não foi possível carregar a Arena.</div>';});"""
D1="""      window._temporada=null;"""
D2="""      window._temporada=null;
      db.collection('config').doc('arena').get().then(function(d){
        var a=d.exists?(d.data()||{}):{};
        window._arenaTorcida={torcida1:a.torcida1||[],torcida2:a.torcida2||[]};
      }).catch(function(){});"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'data-torcer' in js:
    print('PATCH-201 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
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
print('PATCH-201 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
