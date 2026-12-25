# PATCH-212: Aviso da Arena no sino
# Bolinha acende 3 dias antes da abertura e na
# convocacao dos finalistas. Exige o patch-211.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        ov.style.display='flex';
      };
    })();"""
A2="""        ov.style.display='flex';
        Promise.all([
          db.collection('config').doc('temporada').get(),
          db.collection('config').doc('arena').get()
        ]).then(function(r){
          var t=r[0].exists?(r[0].data()||{}):{};
          var a=r[1].exists?(r[1].data()||{}):{};
          var avisos=[];
          if(t.fim){
            var abre=t.fim-86400000;
            var quando=new Date(abre).toLocaleString('pt-BR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'});
            avisos.push(Date.now()>=abre?'🎟️ <b>Agendamento da plateia aberto!</b> Corre pra Arena: são 100 lugares.':'🏟️ O agendamento da plateia da final abre em <b>'+quando+'</b>. São 100 lugares!');
          }
          if(a.finalista1&&a.finalista2&&(currentUser===a.finalista1||currentUser===a.finalista2)){
            avisos.push('🏆 <b>Você foi convocado pra final da Arena!</b> Combine o horário com o outro finalista.');
          }
          if(avisos.length){
            var extra=avisos.map(function(txt){
              return '<button data-aviso-arena="1" style="display:block;width:100%;text-align:left;margin:0 0 8px;padding:12px;border-radius:10px;border:1px solid rgba(255,215,0,0.55);background:rgba(255,215,0,0.08);color:#f0e6d3;cursor:pointer;font-size:15px">'+txt+'</button>';
            }).join('');
            if(lista.innerHTML.indexOf('Nenhum aviso')>=0)lista.innerHTML=extra;
            else lista.innerHTML=extra+lista.innerHTML;
            lista.querySelectorAll('[data-aviso-arena]').forEach(function(b){
              b.onclick=function(){ov.style.display='none';if(typeof abrirArena==='function')abrirArena();};
            });
          }
        }).catch(function(){});
      };
    })();"""
B1="""function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.length;"""
B2="""function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.length+(window._arenaAviso?1:0);"""
C1="""      setInterval(function(){sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';},300);"""
C2="""      setInterval(function(){sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';},300);
      function vigiaArenaSino(){
        if(typeof currentUser==='undefined'||!currentUser||typeof db==='undefined')return;
        Promise.all([
          db.collection('config').doc('temporada').get(),
          db.collection('config').doc('arena').get()
        ]).then(function(r){
          var t=r[0].exists?(r[0].data()||{}):{};
          var a=r[1].exists?(r[1].data()||{}):{};
          var chave='';
          if(t.fim&&Date.now()>=t.fim-86400000-3*86400000)chave='agendamento-'+(t.numero||1);
          if(a.finalista1&&a.finalista2&&(currentUser===a.finalista1||currentUser===a.finalista2))chave='convocacao-'+(a.temporada||1);
          var lido='';try{lido=localStorage.getItem('quoridor_arena_aviso_'+currentUser)||'';}catch(e){}
          window._arenaAviso=!!chave&&lido!==chave;
          window._arenaAvisoChave=chave;
          desenharSino();
        }).catch(function(){});
      }
      setInterval(vigiaArenaSino,60000);setTimeout(vigiaArenaSino,2000);"""
D1="""      sino.onclick=function(){destravarSom();"""
D2="""      sino.onclick=function(){destravarSom();
        if(window._arenaAvisoChave){try{localStorage.setItem('quoridor_arena_aviso_'+(currentUser||''),window._arenaAvisoChave);}catch(e){}window._arenaAviso=false;desenharSino();}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'data-aviso-arena' in js:
    print('PATCH-212 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
for n,a,b in pares:print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-212 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
