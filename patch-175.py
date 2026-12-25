# PATCH-175: Sino fixo ao lado do nivel
# Nao flutua. Aviso so de mensagem e de quem mandou.
# Exige o patch-174.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      sino.style.cssText='position:fixed;top:14px;right:14px;z-index:9998;width:42px;height:42px;border-radius:50%;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.92);font-size:19px;cursor:pointer;display:none';
      document.body.appendChild(sino);"""
A2="""      sino.style.cssText='position:relative;width:38px;height:38px;border-radius:50%;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.92);font-size:17px;cursor:pointer;display:none;vertical-align:middle;margin-left:8px';
      (function(){var nivel=document.getElementById('user-level');if(nivel&&nivel.parentNode){nivel.parentNode.insertBefore(sino,nivel.nextSibling);}else document.body.appendChild(sino);})();"""
B1="""            window._notifs=msgs.slice(0,20).concat(pedidos.map(function(a){return {tipo:'pedido',nome:a.deNome};}));"""
B2="""            window._notifs=msgs.slice(0,20);"""
C1="""          return '<button data-notif="'+i+'" style="display:block;width:100%;text-align:left;margin:0 0 8px;padding:12px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:rgba(255,255,255,0.04);color:#f0e6d3;cursor:pointer;font-size:15px">'+(n.tipo==='mensagem'?'💬 <b>'+escHtml(n.nome)+'</b>: '+escHtml(String(n.texto||'').slice(0,60)):'📩 <b>'+escHtml(n.nome)+'</b> quer ser seu amigo')+'</button>';"""
C2="""          return '<button data-notif="'+i+'" style="display:block;width:100%;text-align:left;margin:0 0 8px;padding:12px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:rgba(255,255,255,0.04);color:#f0e6d3;cursor:pointer;font-size:15px">💬 <b>'+escHtml(n.nome)+'</b> te mandou uma mensagem</button>';"""
D1="""          if(n.tipo==='mensagem'){marcarLido();abrirChatAmigo(n.uid,n.nome);}
          else{window._amigosAba='recebidos';openAmigos();}"""
D2="""          marcarLido();abrirChatAmigo(n.uid,n.nome);"""
E1="""        sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'block':'none';"""
E2="""        sino.style.display=(typeof currentUser!=='undefined'&&currentUser)?'inline-block':'none';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'vertical-align:middle;margin-left:8px' in js:
    print('PATCH-175 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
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
print('PATCH-175 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
