# PATCH-139: Bloquear jogador
# Botao no perfil, aba Bloqueados com desbloquear, e
# bloqueado nao desafia nem manda pedido. Precisa da
# regra create aceitar status bloqueada. Exige o patch-138.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
A1="""data-amigos-aba="enviados">Enviados</button>"""
A2="""data-amigos-aba="enviados">Enviados</button><button class="amigos-aba" data-amigos-aba="bloqueados">Bloqueados</button>"""
B1="""var pedidos=[],amigos=[],enviados=[];"""
B2="""var pedidos=[],amigos=[],enviados=[],bloqueados=[];"""
C1="""if(a.status==='aceita')amigos.push(a);else if(a.para===meuUid)pedidos.push(a);else enviados.push(a);"""
C2="""if(a.status==='bloqueada'){if(a.de===meuUid)bloqueados.push(a);}else if(a.status==='aceita')amigos.push(a);else if(a.para===meuUid)pedidos.push(a);else enviados.push(a);"""
D1="""b.textContent=(t==='amigos'?'Amigos ('+amigos.length+')':t==='recebidos'?'Recebidos ('+pedidos.length+')':'Enviados ('+enviados.length+')');"""
D2="""b.textContent=(t==='amigos'?'Amigos ('+amigos.length+')':t==='recebidos'?'Recebidos ('+pedidos.length+')':t==='bloqueados'?'Bloqueados ('+bloqueados.length+')':'Enviados ('+enviados.length+')');"""
E1="""else h=amigos.length?amigos.map(function(a){return linha(a,'amigo');}).join('')"""
E2="""else if(aba==='bloqueados')h=bloqueados.length?bloqueados.map(function(a){return linha(a,'bloqueado');}).join(''):'<div style="color:#b8a99a;padding:6px">Nenhum jogador bloqueado.</div>';else h=amigos.length?amigos.map(function(a){return linha(a,'amigo');}).join('')"""
F1="""var botoes=tipo==='pedido'?"""
F2="""var botoes=tipo==='bloqueado'?'<button class="amigo-btn" data-acao="desbloquear" data-id="'+a.id+'">Desbloquear</button>':tipo==='pedido'?"""
G1="""if(acao==='remover'){confirmarRemoverAmigo(id,nome);return;}"""
G2="""if(acao==='remover'){confirmarRemoverAmigo(id,nome);return;}if(acao==='desbloquear'){b.disabled=true;db.collection('amizades').doc(id).delete().then(function(){avisoDesafio('Jogador desbloqueado.');}).catch(function(){b.disabled=false;avisoDesafio('Não foi possível desbloquear.');});return;}"""
H1="""    function botaoAmizade(nome,content){"""
H2="""    function botaoBloquear(nome,content){var meuUid=meuUidAmigos(),alvoUid=uidDoJogador(nome);if(!meuUid||!alvoUid||meuUid===alvoUid)return;var bb=document.createElement('button');bb.textContent='🚫 Bloquear jogador';bb.style.cssText='width:100%;margin-top:10px;background:rgba(233,69,96,0.10);border:1px solid rgba(233,69,96,0.5);color:#ff8fa3;border-radius:12px;padding:12px;font-weight:bold;font-size:15px;cursor:pointer;';var ref=db.collection('amizades').doc(amizadeId(meuUid,alvoUid));ref.get().then(function(d){var a=d.exists?(d.data()||{}):{};if(a.status==='bloqueada'&&a.de===meuUid){bb.textContent='✅ Desbloquear jogador';}}).catch(function(){});bb.onclick=function(){ref.get().then(function(d){var a=d.exists?(d.data()||{}):null;if(a&&a.status==='bloqueada'&&a.de===meuUid){ref.delete().then(function(){bb.textContent='🚫 Bloquear jogador';avisoDesafio('Jogador desbloqueado.');});return;}var membros=[meuUid,alvoUid].sort();ref.set({membros:membros,de:meuUid,para:alvoUid,deNome:currentUser,paraNome:nome,status:'bloqueada',criadoEm:Date.now()}).then(function(){bb.textContent='✅ Desbloquear jogador';avisoDesafio('Jogador bloqueado.');}).catch(function(){avisoDesafio('Não foi possível bloquear.');});}).catch(function(){avisoDesafio('Não foi possível bloquear.');});};content.appendChild(bb);}
    function botaoAmizade(nome,content){"""
I1="""content.appendChild(bt);botaoAmizade(nome,content);"""
I2="""content.appendChild(bt);botaoAmizade(nome,content);botaoBloquear(nome,content);"""
J1="""      if(_alvoJog.length&&!rankingOnline(_alvoJog[0])){avisoDesafio('O jogador está offline no momento.');return;}"""
J2="""      if(_alvoJog.length&&!rankingOnline(_alvoJog[0])){avisoDesafio('O jogador está offline no momento.');return;}
      var _meuUidD=meuUidAmigos();if(_meuUidD&&_alvoJog.length&&_alvoJog[0].uid){var _refD=db.collection('amizades').doc(amizadeId(_meuUidD,_alvoJog[0].uid));var _snapD=null;try{_snapD=await _refD.get();}catch(e){}if(_snapD&&_snapD.exists&&(_snapD.data()||{}).status==='bloqueada'){avisoDesafio('Vocês não podem se desafiar: há um bloqueio entre vocês.');return;}}"""
K1="""function desafiarJogador(alvo){"""
K2="""async function desafiarJogador(alvo){"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function botaoBloquear(nome,content){' in js:
    print('PATCH-139 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'js'),('C',C1,C2,'js'),('D',D1,D2,'js'),('E',E1,E2,'js'),('F',F1,F2,'js'),('G',G1,G2,'js'),('H',H1,H2,'js'),('I',I1,I2,'js'),('J',J1,J2,'js'),('K',K1,K2,'js')]
conteudo={'js':js,'html':html}
ck=[]
for n,a,b,t in pares:
    c=conteudo[t].count(a)
    ck.append((n,c))
    print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in [JS,HTML]:
    shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
for n,a,b,t in pares:conteudo[t]=conteudo[t].replace(a,b)
open(JS,'w',encoding='utf-8').write(conteudo['js'])
open(HTML,'w',encoding='utf-8').write(conteudo['html'])
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in [JS,HTML]:shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-139 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
