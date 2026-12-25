# PATCH-206: Agendar plateia extra
# Botao Agendar no lugar do Assistir ate a final.
# Abre 1 dia antes do fim da temporada, maximo 20.
# Exige o patch-205.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        var btnAssistir=document.createElement('button');
        btnAssistir.textContent='👀 Assistir a final ao vivo';"""
A2="""        var btnAssistir=document.createElement('button');
        var _t2=window._temporada;
        var _abreAgendamento=_t2&&_t2.fim?_t2.fim-86400000:0;
        var _agendamentoAberto=_abreAgendamento&&Date.now()>=_abreAgendamento;
        btnAssistir.textContent=_agendamentoAberto?'🎟️ Agendar presença na plateia':'👀 Assistir a final ao vivo';"""
B1="""        btnAssistir.onclick=function(){
          btnAssistir.disabled=true;btnAssistir.textContent='⏳ Procurando a final...';"""
B2="""        btnAssistir.onclick=function(){
          if(_agendamentoAberto){
            if(typeof currentUser==='undefined'||!currentUser){window.avisoJogo('Entre na sua conta pra agendar.');return;}
            db.collection('config').doc('arena').get().then(function(d){
              var a=d.exists?(d.data()||{}):{};
              var plateia=(a.plateia||[]).slice();
              if(plateia.indexOf(currentUser)>=0){window.avisoJogo('✅ Presença já agendada! Teu lugar na plateia está garantido.');return;}
              if(plateia.length>=20){window.avisoJogo('Plateia lotada: os 20 lugares já foram agendados.');return;}
              plateia.push(currentUser);
              return db.collection('config').doc('arena').set({plateia:plateia},{merge:true}).then(function(){
                window.avisoJogo('✅ Presença agendada! Lugar '+(plateia.length)+'/20 da plateia é teu.');
              });
            }).catch(function(){window.avisoJogo('Não foi possível agendar.');});
            return;
          }
          if(_abreAgendamento&&Date.now()<_abreAgendamento){
            window.avisoJogo('🎟️ O agendamento da plateia abre em '+new Date(_abreAgendamento).toLocaleString('pt-BR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})+'. São só 20 lugares!');
            return;
          }
          btnAssistir.disabled=true;btnAssistir.textContent='⏳ Procurando a final...';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Agendar presença na plateia' in js:
    print('PATCH-206 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-206 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
