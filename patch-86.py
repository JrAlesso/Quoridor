# PATCH-86: Correcao da auditoria Q7 - SAIR nao limpa o desafio
# Ao sair da conta, o aviso de desafio ficava na tela de login
# clicavel, a sala do desafio ficava orfa e a proxima conta
# herdava o pendente. Agora o SAIR cancela o desafio enviado,
# recusa os convites recebidos e limpa aviso/fila antes de
# deslogar. Trocar de conta tambem limpa o aviso da conta
# anterior. Exige o patch-85.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function recusarDesafiosRecebidos(motivo){"""
A2="""    function limparDesafioAoSair(){
      cancelarDesafioPendente(false);
      recusarDesafiosRecebidos('saiu');
      window._desafiosVistos={};window._desafiando=false;
      var a=document.getElementById('desafio-aviso');if(a)a.style.display='none';
    }
    function recusarDesafiosRecebidos(motivo){"""
B1="""    if (btnLogout) btnLogout.addEventListener('click', function () { logoutUser(); });"""
B2="""    if (btnLogout) btnLogout.addEventListener('click', function () { limparDesafioAoSair(); logoutUser(); });"""
C1="""        if(window._vigiaDesafioOff){try{window._vigiaDesafioOff();}catch(e){}window._vigiaDesafioOff=null;}"""
C2="""        var _bSair=document.getElementById('desafio-banner');if(_bSair)_bSair.style.display='none';
        window._desafioFila=[];window._desafioMostrando=false;window._desafioMostrandoId=null;window._desafiosVistos={};
        if(window._vigiaDesafioOff){try{window._vigiaDesafioOff();}catch(e){}window._vigiaDesafioOff=null;}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function limparDesafioAoSair(){' in js:
    print('PATCH-86 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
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
print('PATCH-86 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
