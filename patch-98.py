# PATCH-98: Auditoria I17 - lista de salas mostra desafio morto
# A lista mostrava desafio ja recusado, vencido ou abandonado
# como sala aberta, e a contagem incluia sala escondida. Agora
# so aparece sala viva de verdade, a contagem e das que aparecem
# e o nome da sala entra como texto puro. Exige o patch-97.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          if (statusEl) statusEl.textContent = '📋 ' + snapshot.size + ' sala(s) disponível(eis)';"""
A2="""          var mostradas = 0;"""
B1="""            var data = doc.data();
            if (data.desafioPara && data.desafioPara.toLowerCase() !== (currentUser || '').toLowerCase()) return;"""
B2="""            var data = doc.data();
            if (data.desafioRecusado) return;
            if (data.desafioExpiraEm && data.desafioExpiraEm <= Date.now()) return;
            if (data.lastSeen1 && Date.now() - data.lastSeen1 > 120000) return;
            if (data.desafioPara && data.desafioPara.toLowerCase() !== (currentUser || '').toLowerCase()) return;
            mostradas++;"""
C1="""              '<span style="color:#f0e6d3;font-weight:bold;">' + jogador + ' ' + cadeado + '</span>' +"""
C2="""              '<span style="color:#f0e6d3;font-weight:bold;">' + escHtml(jogador) + ' ' + cadeado + '</span>' +"""
D1="""          lista.querySelectorAll('.sala-btn').forEach(function(btn) {"""
D2="""          if (!mostradas) {
            lista.innerHTML = '<div class="history-empty" style="padding:20px;text-align:center;color:#666;">📭 Nenhuma sala aberta.<br>Crie uma para começar!</div>';
            if (statusEl) statusEl.textContent = '💡 Nenhuma sala disponível. Crie uma!';
          } else if (statusEl) {
            statusEl.textContent = '📋 ' + mostradas + ' sala(s) disponível(eis)';
          }

          lista.querySelectorAll('.sala-btn').forEach(function(btn) {"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'var mostradas = 0;' in js:
    print('PATCH-98 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-98 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
