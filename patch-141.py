# PATCH-141: Amigos nao fica por cima da partida (Q1)
# nem aberto ao sair da conta (I7)
# Q1: hideAllOverlays passa a incluir amigos-overlay e
# amigos-confirmar-overlay e chama closeAmigos() pra
# desligar o listener. iniciarJogoOnline ja chama
# hideAllOverlays, entao aceitar desafio com Amigos
# aberto, desafiar amigo e ele aceitar, e entrar em
# sala fecham Amigos e o confirmar antes do tabuleiro.
# closeAmigos tambem fecha o card de confirmar remover.
# I7: o botao SAIR chama limparAmigosAoSair() junto do
# limparDesafioAoSair(): fecha Amigos/confirmar, desliga
# o listener e limpa busca, resultado, lista, subtitulo
# e relacionados, pra proxima conta nao ver a anterior.
# Exige os patches 136 e 139 (overlay de confirmar).
# So mexe no script.js; o index.html e so lido pra
# conferir a exigencia. Nao precisa de regra nova.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
A1="""    function closeAmigos(){var ov=document.getElementById('amigos-overlay');if(ov)ov.classList.remove('show');if(window._amigosOff){window._amigosOff();window._amigosOff=null;window._amigosUid=null;}}"""
A2="""    function closeAmigos(){var ov=document.getElementById('amigos-overlay');if(ov)ov.classList.remove('show');var oc=document.getElementById('amigos-confirmar-overlay');if(oc)oc.classList.remove('show');if(window._amigosOff){window._amigosOff();window._amigosOff=null;window._amigosUid=null;}}
    function limparAmigosAoSair(){closeAmigos();clearTimeout(window._amigosBuscaTimer);var b=document.getElementById('amigos-busca');if(b)b.value='';var r=document.getElementById('amigos-busca-resultado');if(r)r.innerHTML='';var l=document.getElementById('amigos-list');if(l)l.innerHTML='';var s=document.getElementById('amigos-subtitulo');if(s)s.textContent='';window._relacionadosUids={};window._amigosAba='amigos';window._amigosForcar=false;}"""
B1="""      ['win-overlay','config-overlay','stats-overlay','profile-overlay','history-overlay','titles-overlay','inspect-overlay','skins-overlay','ranks-overlay','medals-overlay','sala-overlay','ranking-overlay'].forEach(function(id) { document.getElementById(id).classList.remove('show'); });"""
B2="""      ['win-overlay','config-overlay','stats-overlay','profile-overlay','history-overlay','titles-overlay','inspect-overlay','skins-overlay','ranks-overlay','medals-overlay','sala-overlay','ranking-overlay','amigos-overlay','amigos-confirmar-overlay'].forEach(function(id) { document.getElementById(id).classList.remove('show'); });
      if (typeof closeAmigos === 'function') closeAmigos();"""
C1="""    if (btnLogout) btnLogout.addEventListener('click', function () { limparDesafioAoSair(); logoutUser(); });"""
C2="""    if (btnLogout) btnLogout.addEventListener('click', function () { limparDesafioAoSair(); limparAmigosAoSair(); logoutUser(); });"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function limparAmigosAoSair()' in js:
    print('PATCH-141 ja aplicado. Nada foi alterado.');sys.exit(0)
if 'id="amigos-confirmar-overlay"' not in html or 'function confirmarRemoverAmigo(id,nome){' not in js:
    print('ERRO: exige os patches 136 e 139 antes. Nada foi alterado.');sys.exit(1)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
ck=[]
for n,a,b in pares:
    c=js.count(a)
    ck.append((n,c))
    print(n+':',c)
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
print('PATCH-141 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
