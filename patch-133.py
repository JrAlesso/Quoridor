# PATCH-133: Bolinha online ao vivo, sem delay
# Presenca a cada 10s, verde por 25s, SAIR/fechar marca
# offline na hora, e a lista de jogadores escuta o servidor
# sempre: logou, a bolinha verde aparece na Classificacao,
# no card e nos Amigos sem fechar e abrir. Exige o patch-132.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        // pro documento do jogador, no maximo a cada 30s.
        if (firebase.auth().currentUser.uid === window.currentUserId && Date.now() - (window._presencaEm || 0) >= 30000) {"""
A2="""        // pro documento do jogador, a cada 10s.
        if (firebase.auth().currentUser && firebase.auth().currentUser.uid === window.currentUserId && Date.now() - (window._presencaEm || 0) >= 10000) {"""
B1="""function rankingOnline(p){return !!(p&&p.on&&Date.now()-p.on<70000);}"""
B2="""function rankingOnline(p){return !!(p&&p.on&&Date.now()-p.on<25000);}"""
C1="""            var _docFechar = db.collection('sessions').doc(window.currentUserId);
            _docFechar.set({ lastSeen: 0, deviceId: null, tabId: null }, { merge: true }).catch(function () {});
            _docFechar.delete().catch(function () {});"""
C2="""            var _docFechar = db.collection('sessions').doc(window.currentUserId);
            _docFechar.set({ lastSeen: 0, deviceId: null, tabId: null }, { merge: true }).catch(function () {});
            _docFechar.delete().catch(function () {});
            db.collection('users').doc(window.currentUserId).set({ lastSeenOnline: 0 }, { merge: true }).catch(function () {});"""
D1="""            var _docFechar2 = db.collection('sessions').doc(window.currentUserId);
            _docFechar2.set({ lastSeen: 0, deviceId: null, tabId: null }, { merge: true }).catch(function () {});
            _docFechar2.delete().catch(function () {});"""
D2="""            var _docFechar2 = db.collection('sessions').doc(window.currentUserId);
            _docFechar2.set({ lastSeen: 0, deviceId: null, tabId: null }, { merge: true }).catch(function () {});
            _docFechar2.delete().catch(function () {});
            db.collection('users').doc(window.currentUserId).set({ lastSeenOnline: 0 }, { merge: true }).catch(function () {});"""
E1="""      var a=document.getElementById('desafio-aviso');if(a)a.style.display='none';
    }"""
E2="""      var a=document.getElementById('desafio-aviso');if(a)a.style.display='none';
      if(window.currentUserId)db.collection('users').doc(window.currentUserId).set({lastSeenOnline:0},{merge:true}).catch(function(){});
    }"""
F1="""function ligarRankingTempoReal(){if(window.rankingTempoRealOff)return;try{var primeira=true;window.rankingTempoRealOff=db.collection('users').onSnapshot(function(snap){window._rankingJogadores=coletarJogadoresRanking(snap);if(primeira){primeira=false;return;}var ov=document.getElementById('ranking-overlay');if(!ov||!ov.classList.contains('show'))return;clearTimeout(window.rankingTempoRealTimer);window.rankingTempoRealTimer=setTimeout(function(){var ov2=document.getElementById('ranking-overlay');if(ov2&&ov2.classList.contains('show'))renderRanking();},800);},function(){window.rankingTempoRealOff=null;var sub=document.getElementById('ranking-subtitulo');if(sub)sub.textContent=sub.textContent.replace(' • ● ao vivo','');});}catch(e){window.rankingTempoRealOff=null;}}"""
F2="""function ligarRankingTempoReal(){if(window.rankingTempoRealOff)return;try{window.rankingTempoRealOff=db.collection('users').onSnapshot(function(snap){window._rankingJogadores=coletarJogadoresRanking(snap);clearTimeout(window.rankingTempoRealTimer);window.rankingTempoRealTimer=setTimeout(function(){var ov=document.getElementById('ranking-overlay');if(ov&&ov.classList.contains('show'))renderRanking();var oa=document.getElementById('amigos-overlay');if(oa&&oa.classList.contains('show')){window._amigosForcar=true;renderAmigos();}},300);},function(){window.rankingTempoRealOff=null;var sub=document.getElementById('ranking-subtitulo');if(sub)sub.textContent=sub.textContent.replace(' • ● ao vivo','');});}catch(e){window.rankingTempoRealOff=null;}}"""
G1="""function closeRanking(){clearTimeout(window.rankingBuscaTimer);desligarRankingTempoReal();"""
G2="""function closeRanking(){clearTimeout(window.rankingBuscaTimer);"""
H1="""function openAmigos(){var ov=document.getElementById('amigos-overlay');if(!ov)return;ov.classList.add('show');renderAmigos();}"""
H2="""function openAmigos(){var ov=document.getElementById('amigos-overlay');if(!ov)return;ov.classList.add('show');ligarRankingTempoReal();renderAmigos();}"""
I1="""    function desligarRankingTempoReal(){clearTimeout(window.rankingTempoRealTimer);if(window.rankingTempoRealOff){try{window.rankingTempoRealOff();}catch(e){}window.rankingTempoRealOff=null;}}
"""
I2=""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Date.now()-p.on<25000' in js:
    print('PATCH-133 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2),('F',F1,F2),('G',G1,G2),('H',H1,H2),('I',I1,I2)]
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
print('PATCH-133 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
