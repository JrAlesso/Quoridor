# PATCH-99: Auditorias I22+I20 - vigia religa e desafio orfao
# Se a conexao do vigia de desafios caia, ele nunca religava ate
# relogar. Agora ele tenta de novo sozinho. A lista de salas
# para de escutar durante a partida, o aviso de "em partida" nao
# segura desafio por 90s em partida abandonada, e desafio
# recusado/vencido nao bloqueia desafiar de novo.
# Exige o patch-98.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""window._desafioFila.push({id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0});exibirDesafio();});
        },function(){});"""
A2="""window._desafioFila.push({id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0});exibirDesafio();});
        },function(){window._vigiaDesafioOff=null;window._vigiaDesafioQuem=null;});"""
B1="""    function iniciarJogoOnline(salald, nomeJogador, data) {
      if (typeof closeRanking === 'function') closeRanking();"""
B2="""    function iniciarJogoOnline(salald, nomeJogador, data) {
      if (listaSalasUnsubscribe) { try { listaSalasUnsubscribe(); } catch(e) {} listaSalasUnsubscribe = null; }
      if (typeof closeRanking === 'function') closeRanking();"""
C1="""if(Date.now()-ls<90000)achou=true;"""
C2="""if(Date.now()-ls<45000)achou=true;"""
D1="""var vivo=(Date.now()-(dt.lastSeen1||0)<300000)"""
D2="""if(dt.desafioPara&&(dt.desafioRecusado||(dt.desafioExpiraEm&&dt.desafioExpiraEm<=Date.now()))){db.collection('salas').doc(d.id).delete().catch(function(){});return;}var vivo=(Date.now()-(dt.lastSeen1||0)<300000)"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_vigiaDesafioQuem=null;});' in js:
    print('PATCH-99 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-99 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
