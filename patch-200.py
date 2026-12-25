# PATCH-200: Convocacao dos finalistas
# Temporada encerrada congela top 2 + 3o lugar em
# config/arena. Exige o patch-199.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        lista.sort(function(a,b){return (b.e-a.e)||(b.v-a.v)||a.n.localeCompare(b.n);});
        var f1=lista[0],f2=lista[1],terceiro=lista[2];"""
A2="""        lista.sort(function(a,b){return (b.e-a.e)||(b.v-a.v)||a.n.localeCompare(b.n);});
        var f1=lista[0],f2=lista[1],terceiro=lista[2];
        var _t=window._temporada;
        if(_t&&_t.fim&&Date.now()>=_t.fim&&f1&&f2){
          db.collection('config').doc('arena').get().then(function(d){
            var atual=d.exists?(d.data()||{}):{};
            if(atual.temporada===_t.numero)return;
            db.collection('config').doc('arena').set({
              temporada:_t.numero,
              finalista1:f1.n,finalista2:f2.n,
              terceiro:terceiro?terceiro.n:'',
              tituloTerceiro:'Lenda da Temporada '+_t.numero,
              status:'aguardando_horario',
              placar:[0,0],criadoEm:Date.now()
            }).catch(function(){});
          }).catch(function(){});
        }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if "aguardando_horario" in js:
    print('PATCH-200 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-200 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
