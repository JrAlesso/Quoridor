# PATCH-82: Correcao da auditoria Q4 - maiuscula no login
# Quem cadastrou "Manu" e entra digitando "manu" nunca recebia o
# desafio: o login guardava o nome digitado e a comparacao era
# exata. Agora o login guarda o nome canonico do cadastro e o
# desafio compara sem diferenciar maiuscula de minuscula (campo
# desafioParaLower). Tambem some o autodesafio e a propria linha
# volta a ser reconhecida. Exige o patch-81.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""                        var ok = await loginUser(username, password);
                        if (ok) {
                            if (err) err.textContent = '';
                            if (typeof goToModeScreen === 'function') goToModeScreen(username);"""
A2="""                        var ok = await loginUser(username, password);
                        if (ok) {
                            if (err) err.textContent = '';
                            if (typeof goToModeScreen === 'function') goToModeScreen(currentUser || username);"""
B1="""                    var okLogin = typeof loginUser === 'function' && await loginUser(username, password);
                    if (okLogin) {
                        if (err) err.textContent = '';
                        if (typeof goToModeScreen === 'function') goToModeScreen(username);"""
B2="""                    var okLogin = typeof loginUser === 'function' && await loginUser(username, password);
                    if (okLogin) {
                        if (err) err.textContent = '';
                        if (typeof goToModeScreen === 'function') goToModeScreen(currentUser || username);"""
C1="""            var ok = await originalLoginUser(username, password);
            if (ok) {
                setCurrentUser(username);"""
C2="""            var ok = await originalLoginUser(username, password);
            if (ok) {
                setCurrentUser(currentUser || username);"""
D1="""        desafioPara: desafioPara || ''"""
D2="""        desafioPara: desafioPara || '',
        desafioParaLower: desafioPara ? desafioPara.toLowerCase() : ''"""
E1="""        window._vigiaDesafioOff=db.collection('salas').where('desafioPara','==',eu).onSnapshot(function(snap){"""
E2="""        window._vigiaDesafioOff=db.collection('salas').where('desafioParaLower','==',eu.toLowerCase()).onSnapshot(function(snap){"""
F1="""        if (data.desafioPara && data.desafioPara !== nomeJogador) {"""
F2="""        if (data.desafioPara && data.desafioPara.toLowerCase() !== nomeJogador.toLowerCase()) {"""
G1="""            if (data.desafioPara && data.desafioPara !== currentUser) return;"""
G2="""            if (data.desafioPara && data.desafioPara.toLowerCase() !== (currentUser || '').toLowerCase()) return;"""
H1="""            var jogador = (data.desafioPara && data.desafioPara === currentUser) ?"""
H2="""            var jogador = (data.desafioPara && data.desafioPara.toLowerCase() === (currentUser || '').toLowerCase()) ?"""
I1="""      if(alvo===currentUser)return;"""
I2="""      if(alvo.toLowerCase()===(currentUser||'').toLowerCase())return;"""
J1="""if(comDesafio&&nome!==currentUser){"""
J2="""if(comDesafio&&nome.toLowerCase()!==(currentUser||'').toLowerCase()){"""
K1="""function comparacao(o){if(typeof currentUser=='undefined'||nome===currentUser||typeof getStats!='function')return[];"""
K2="""function comparacao(o){if(typeof currentUser=='undefined'||nome.toLowerCase()===(currentUser||'').toLowerCase()||typeof getStats!='function')return[];"""
L1="""if(typeof currentUser!='undefined'&&nome===currentUser){render(dados(getStats()));return;}"""
L2="""if(typeof currentUser!='undefined'&&currentUser&&nome.toLowerCase()===currentUser.toLowerCase()){render(dados(getStats()));return;}"""
M1="""eu=typeof currentUser!='undefined'&&currentUser&&p.n===currentUser;"""
M2="""eu=typeof currentUser!='undefined'&&currentUser&&p.n.toLowerCase()===currentUser.toLowerCase();"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'desafioParaLower' in js:
    print('PATCH-82 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,1),('B',B1,B2,1),('C',C1,C2,1),('D',D1,D2,1),('E',E1,E2,1),('F',F1,F2,1),('G',G1,G2,1),('H',H1,H2,1),('I',I1,I2,1),('J',J1,J2,1),('K',K1,K2,1),('L',L1,L2,1),('M',M1,M2,2)]
ck=[(n,js.count(a),e) for n,a,b,e in pares]
for n,c,e in ck:print(n+':',c)
if not all(c==e for n,c,e in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b,e in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-82 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
