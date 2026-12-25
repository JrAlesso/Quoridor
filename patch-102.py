# PATCH-102: Auditoria I18+C14 - erros visiveis e fila em ordem
# O aviso "Desafio enviado" aparecia antes de confirmar que a
# sala foi criada, e erro ao aceitar pela lista/banner ficava
# escondido na tela de salas. Agora o aviso so vem com a sala
# criada, erro de entrada aparece em aviso na tela, e a fila de
# desafios mostra na ordem que chegaram. Exige o patch-101.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        avisoDesafio('⚔️ Desafio enviado pra '+alvo+'. Aguardando resposta...');
        criarSala(currentUser,'','⚔️ Desafio pra '+alvo,alvo);"""
A2="""        criarSala(currentUser,'','⚔️ Desafio pra '+alvo,alvo);"""
B1="""        if (desafioPara) { window._desafioPendenteId = salald;"""
B2="""        if (desafioPara) { avisoDesafio('⚔️ Desafio enviado pra ' + desafioPara + '. Aguardando resposta...'); window._desafioPendenteId = salald;"""
C1="""window._desafioFila.push({id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0,rodadas:dt.rodadas||1,tempo:dt.tempo||30});"""
C2="""window._desafioFila.push({id:d.id,quem:dt.jogador1,expiraEm:dt.desafioExpiraEm||0,rodadas:dt.rodadas||1,tempo:dt.tempo||30,chegouEm:Date.now()});window._desafioFila.sort(function(a,b){return (a.chegouEm||0)-(b.chegouEm||0);});"""
D1="""          document.getElementById('sala-status').textContent = '❌ Sala não encontrada.';"""
D2="""          document.getElementById('sala-status').textContent = '❌ Sala não encontrada.';
          if (typeof avisoDesafio === 'function') avisoDesafio('❌ Sala não encontrada.');"""
E1="""          document.getElementById('sala-status').textContent = '❌ Sala já finalizada.';"""
E2="""          document.getElementById('sala-status').textContent = '❌ Sala já finalizada.';
          if (typeof avisoDesafio === 'function') avisoDesafio('❌ Sala já finalizada.');"""
F1="""          document.getElementById('sala-status').textContent = '❌ Esta sala é um desafio para outro jogador.';"""
F2="""          document.getElementById('sala-status').textContent = '❌ Esta sala é um desafio para outro jogador.';
          if (typeof avisoDesafio === 'function') avisoDesafio('❌ Esta sala é um desafio para outro jogador.');"""
G1="""          document.getElementById('sala-status').textContent = '❌ Sala cheia.';"""
G2="""          document.getElementById('sala-status').textContent = '❌ Sala cheia.';
          if (typeof avisoDesafio === 'function') avisoDesafio('❌ Sala cheia.');"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'chegouEm:Date.now()' in js:
    print('PATCH-102 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-102 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
