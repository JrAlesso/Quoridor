# PATCH-182: Notificacao agrupada com tempo
# Um aviso por amigo com quantidade e ha quanto tempo.
# Exige o patch-181.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""            window._notifs=msgs.slice(0,20);"""
A2="""            var grupos={};
            msgs.forEach(function(m){if(!grupos[m.uid])grupos[m.uid]={tipo:'mensagem',uid:m.uid,nome:m.nome,em:m.em,qtd:0};grupos[m.uid].qtd++;if(m.em>grupos[m.uid].em)grupos[m.uid].em=m.em;});
            window._notifs=Object.keys(grupos).map(function(k){return grupos[k];}).sort(function(x,y){return y.em-x.em;});"""
B1="""          return '<button data-notif="'+i+'" style="display:block;width:100%;text-align:left;margin:0 0 8px;padding:12px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:rgba(255,255,255,0.04);color:#f0e6d3;cursor:pointer;font-size:15px">💬 <b>'+escHtml(n.nome)+'</b> te mandou uma mensagem</button>';"""
B2="""          var _min=Math.max(0,Math.floor((Date.now()-n.em)/60000));
          var _quando=_min<1?'agora mesmo':_min<60?('há '+_min+' min'):_min<1440?('há '+Math.floor(_min/60)+'h'):('há '+Math.floor(_min/1440)+'d');
          var _data=new Date(n.em).toLocaleString('pt-BR',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'});
          return '<button data-notif="'+i+'" style="display:block;width:100%;text-align:left;margin:0 0 8px;padding:12px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:rgba(255,255,255,0.04);color:#f0e6d3;cursor:pointer;font-size:15px">💬 <b>'+escHtml(n.nome)+'</b> te mandou '+(n.qtd>1?('<b>'+n.qtd+' mensagens</b>'):'uma mensagem')+'<div style="color:#b8a99a;font-size:12px;margin-top:3px">'+_quando+' • '+_data+'</div></button>';"""
C1="""      function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.length;"""
C2="""      function desenharSino(){var b=document.getElementById('sino-bolinha');if(!b)return;var n=window._notifs.reduce(function(s,x){return s+(x.qtd||1);},0);"""
D1="""collection('mensagens').orderBy('em','desc').limit(5).get()"""
D2="""collection('mensagens').orderBy('em','desc').limit(50).get()"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'var grupos={};' in js:
    print('PATCH-182 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-182 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
