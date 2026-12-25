# PATCH-84: Correcao da auditoria Q8 - clique duplo em Desafiar
# Dois cliques rapidos criavam duas salas de desafio e quem
# desafiou podia nao ser chamado pro tabuleiro. Agora uma trava
# segura o segundo clique ate o desafio sair ou dar erro. De
# quebra, o desafio anterior so e cancelado depois de validar o
# novo alvo (auditoria I15): desafiar quem esta em partida nao
# apaga mais o desafio que ja estava pendente.
# Exige o patch-83.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""      if(window._desafioPendenteId){cancelarDesafioPendente(false);}else if(typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já tem uma sala aberta ou está numa partida.');return;}"""
A2="""      if(window._desafiando){avisoDesafio('Aguarde, enviando desafio...');return;}
      if(!window._desafioPendenteId&&typeof isOnlineMode!='undefined'&&isOnlineMode&&salaAtual){alert('Você já tem uma sala aberta ou está numa partida.');return;}
      window._desafiando=true;"""
B1="""        if(emPartida(rs[0],1)||emPartida(rs[1],2)){alert('O jogador desafiado está em uma partida no momento.');return;}"""
B2="""        if(emPartida(rs[0],1)||emPartida(rs[1],2)){window._desafiando=false;alert('O jogador desafiado está em uma partida no momento.');return;}"""
C1="""        snap.forEach(function(d){if(d.id===window._desafioCanceladoId)return;"""
C2="""        snap.forEach(function(d){if(d.id===window._desafioCanceladoId||d.id===window._desafioPendenteId)return;"""
D1="""        if(jaTem){alert('Você já tem uma sala aberta. Feche ela antes de desafiar.');return;}
        if(typeof closeInspect=='function')closeInspect();"""
D2="""        if(jaTem){window._desafiando=false;alert('Você já tem uma sala aberta. Feche ela antes de desafiar.');return;}
        if(window._desafioPendenteId)cancelarDesafioPendente(false);
        if(typeof closeInspect=='function')closeInspect();"""
E1="""      }).catch(function(){alert('Erro ao desafiar. Tente de novo.');});"""
E2="""      }).catch(function(){window._desafiando=false;alert('Erro ao desafiar. Tente de novo.');});"""
F1="""        if (desafioPara) { window._desafioPendenteId = salald; window._desafioPendenteAlvo = desafioPara; }"""
F2="""        if (desafioPara) { window._desafioPendenteId = salald; window._desafioPendenteAlvo = desafioPara; window._desafiando = false; }"""
G1="""      }).catch(function(err) {
        document.getElementById('sala-status').textContent = '❌ Erro ao criar sala: ' + err.message;
      });"""
G2="""      }).catch(function(err) {
        window._desafiando = false;
        document.getElementById('sala-status').textContent = '❌ Erro ao criar sala: ' + err.message;
        if (desafioPara) avisoDesafio('Erro ao enviar o desafio. Tente de novo.');
      });"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'window._desafiando=true;' in js:
    print('PATCH-84 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2),('G',G1,G2)]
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
print('PATCH-84 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
