# PATCH-199: Temporada de 3 meses
# Contagem regressiva na Arena. Documento config/temporada
# guarda numero, inicio e fim. Exige o patch-198.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      var corpo=document.getElementById('arena-corpo');
      corpo.innerHTML='<div style="color:#b8a99a;padding:12px;text-align:center">Carregando finalistas...</div>';
      ov.style.display='flex';"""
A2="""      var corpo=document.getElementById('arena-corpo');
      corpo.innerHTML='<div style="color:#b8a99a;padding:12px;text-align:center">Carregando finalistas...</div>';
      ov.style.display='flex';
      window._temporada=null;
      db.collection('config').doc('temporada').get().then(function(d){
        if(d.exists){window._temporada=d.data()||{};return null;}
        var agora=Date.now();
        var nova={numero:1,inicio:agora,fim:agora+90*86400000};
        return db.collection('config').doc('temporada').set(nova).then(function(){window._temporada=nova;});
      }).catch(function(){});"""
B1="""          '<div style="text-align:center;color:#b8a99a;font-size:12px;margin-top:16px">⏳ Aguardando o fim da temporada. O horário da final é combinado pelos dois finalistas.</div>';"""
B2="""          '<div style="text-align:center;color:#b8a99a;font-size:12px;margin-top:16px">'+(function(){var t=window._temporada;if(!t||!t.fim)return '⏳ Temporada de 3 meses. O horário da final é combinado pelos dois finalistas.';var falta=t.fim-Date.now();if(falta<=0)return '🏁 Temporada encerrada! Finalistas convocados pra Arena.';var dias=Math.floor(falta/86400000),horas=Math.floor(falta%86400000/3600000);return '⏳ Temporada '+(t.numero||1)+' termina em '+(dias>0?dias+'d ':'')+horas+'h. O horário da final é combinado pelos dois finalistas.';})()+'</div>';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if "_temporada" in js:
    print('PATCH-199 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-199 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
