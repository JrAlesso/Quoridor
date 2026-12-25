# PATCH-87: Correcao da auditoria Q6 - desafio sem prazo
# O convite nao expirava: aviso fantasma continuava aceitavel e
# quem desafiou esperava sem prazo. Agora o desafio expira em
# 60 segundos: o aviso mostra a contagem, some sozinho ao zerar
# e quem desafiou recebe "O jogador nao respondeu ao desafio."
# Exige o patch-86.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      var id=window._desafioPendenteId;
      window._desafioCanceladoId=id;"""
A2="""      var id=window._desafioPendenteId;
      clearTimeout(window._desafioExpiraTimer);
      window._desafioCanceladoId=id;"""
B1="""      var msg=document.createElement('div');msg.textContent='⚔️ '+item.quem+' te desafiou pra uma partida!';b.appendChild(msg);"""
B2="""      var msg=document.createElement('div');b.appendChild(msg);
      var pintarContagem=function(){var r=item.expiraEm?Math.max(0,Math.ceil((item.expiraEm-Date.now())/1000)):null;msg.textContent='⚔️ '+item.quem+' te desafiou pra uma partida!'+(r!==null?' ('+r+'s)':'');if(r!==null&&r<=0){clearInterval(window._desafioContagemTimer);b.style.display='none';window._desafioMostrando=false;window._desafioMostrandoId=null;exibirDesafio();}};
      pintarContagem();clearInterval(window._desafioContagemTimer);window._desafioContagemTimer=setInterval(pintarContagem,500);"""
C1="""      ok.onclick=function(){b.style.display='none';"""
C2="""      ok.onclick=function(){clearInterval(window._desafioContagemTimer);b.style.display='none';"""
D1="""      no.onclick=function(){b.style.display='none';"""
D2="""      no.onclick=function(){clearInterval(window._desafioContagemTimer);b.style.display='none';"""
E1="""          var _vivos={};snap.forEach(function(d){var _dt=d.data();if(_dt.status==='esperando'&&!_dt.desafioRecusado)_vivos[d.id]=true;});"""
E2="""          var _vivos={};snap.forEach(function(d){var _dt=d.data();if(_dt.status==='esperando'&&!_dt.desafioRecusado&&(!_dt.desafioExpiraEm||_dt.desafioExpiraEm>Date.now()))_vivos[d.id]=true;});"""
F1="""window._desafioFila.push({id:d.id,quem:dt.jogador1});"""
F2="""window._desafioFila.push({id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0});"""
G1="""if(Date.now()-(dt.lastSeen1||0)>120000)return;"""
G2="""if(Date.now()-(dt.lastSeen1||0)>120000||(dt.desafioExpiraEm&&dt.desafioExpiraEm<=Date.now()))return;"""
H1="""        desafioParaLower: desafioPara ? desafioPara.toLowerCase() : ''"""
H2="""        desafioParaLower: desafioPara ? desafioPara.toLowerCase() : '',
        desafioExpiraEm: desafioPara ? Date.now() + 60000 : 0"""
I1="""        if (desafioPara) { window._desafioPendenteId = salald; window._desafioPendenteAlvo = desafioPara; window._desafiando = false; }"""
I2="""        if (desafioPara) { window._desafioPendenteId = salald; window._desafioPendenteAlvo = desafioPara; window._desafiando = false; clearTimeout(window._desafioExpiraTimer); window._desafioExpiraTimer = setTimeout(function() { if (window._desafioPendenteId === salald) { cancelarDesafioPendente(false); avisoDesafio('O jogador não respondeu ao desafio.'); } }, 60000); }"""
J1="""      var item=fila.shift();window._desafioMostrando=true;window._desafioMostrandoId=item.id;"""
J2="""      var item=fila.shift();while(item&&item.expiraEm&&item.expiraEm<=Date.now())item=fila.shift();if(!item)return;window._desafioMostrando=true;window._desafioMostrandoId=item.id;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'desafioExpiraEm' in js:
    print('PATCH-87 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2),('G',G1,G2),('H',H1,H2),('I',I1,I2),('J',J1,J2)]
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
print('PATCH-87 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
