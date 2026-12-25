# PATCH-136: Confirmacao de remover amigo profissional
# Sai o confirm generico do navegador, entra um card do
# proprio jogo, nas cores dele. Exige o patch-134.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
CSS=os.path.join(R,'public','style.css')
A1="""<button id="btn-close-amigos">FECHAR</button></div></div>"""
A2="""<button id="btn-close-amigos">FECHAR</button></div></div>
  <div id="amigos-confirmar-overlay"><div id="amigos-confirmar-card"><div class="amigos-confirmar-icone">👥</div><h2>Remover amigo?</h2><p id="amigos-confirmar-texto"></p><div class="amigos-confirmar-botoes"><button id="amigos-confirmar-cancelar">Cancelar</button><button id="amigos-confirmar-remover">Remover</button></div></div></div>"""
B1="""#amigos-overlay,#skins-overlay"""
B2="""#amigos-overlay,#amigos-confirmar-overlay,#skins-overlay"""
C1="""#amigos-overlay.show,#skins-overlay.show"""
C2="""#amigos-overlay.show,#amigos-confirmar-overlay.show,#skins-overlay.show"""
D1="""#amigos-card,#skins-card"""
D2="""#amigos-card,#amigos-confirmar-card,#skins-card"""
E1="""    #btn-close-amigos{margin-top:14px;"""
E2="""    #amigos-confirmar-overlay{z-index:1003}
    #amigos-confirmar-card{text-align:center;max-width:340px}
    .amigos-confirmar-icone{font-size:38px;margin-bottom:6px}
    #amigos-confirmar-card h2{color:#d4a373;font-size:18px;margin-bottom:8px}
    #amigos-confirmar-texto{color:#b8a99a;font-size:14px;line-height:1.5;margin-bottom:18px}
    .amigos-confirmar-botoes{display:flex;gap:10px}
    .amigos-confirmar-botoes button{flex:1;border-radius:12px;padding:13px;font-weight:900;font-size:15px;cursor:pointer}
    #amigos-confirmar-cancelar{background:rgba(255,215,140,0.10);border:1px solid rgba(212,163,115,0.45);color:#f0e6d3}
    #amigos-confirmar-remover{background:rgba(233,69,96,0.16);border:1px solid rgba(233,69,96,0.6);color:#ff8fa3}
    #btn-close-amigos{margin-top:14px;"""
F1="""if(acao==='remover'&&!confirm('Remover '+(nome||'este jogador')+' dos seus amigos?'))return;b.disabled=true;"""
F2="""if(acao==='remover'){confirmarRemoverAmigo(id,nome);return;}b.disabled=true;"""
G1="""    function acaoAmigos(ev){"""
G2="""    function confirmarRemoverAmigo(id,nome){var ov=document.getElementById('amigos-confirmar-overlay');var tx=document.getElementById('amigos-confirmar-texto');if(!ov||!tx)return;tx.textContent='Você vai remover '+(nome||'este jogador')+' da sua lista de amigos. Ele não será avisado.';ov.classList.add('show');document.getElementById('amigos-confirmar-cancelar').onclick=function(){ov.classList.remove('show');};document.getElementById('amigos-confirmar-remover').onclick=function(){ov.classList.remove('show');db.collection('amizades').doc(id).delete().then(function(){avisoDesafio('Amigo removido.');}).catch(function(){avisoDesafio('Não foi possível remover.');});};}
    function acaoAmigos(ev){"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function confirmarRemoverAmigo(id,nome){' in js:
    print('PATCH-136 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'css'),('C',C1,C2,'css'),('D',D1,D2,'css'),('E',E1,E2,'css'),('F',F1,F2,'js'),('G',G1,G2,'js')]
conteudo={'js':js,'html':html,'css':css}
ck=[(n,conteudo[t].count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in [JS,HTML,CSS]:
    shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
for n,a,b,t in pares:conteudo[t]=conteudo[t].replace(a,b)
open(JS,'w',encoding='utf-8').write(conteudo['js'])
open(HTML,'w',encoding='utf-8').write(conteudo['html'])
open(CSS,'w',encoding='utf-8').write(conteudo['css'])
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in [JS,HTML,CSS]:shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-136 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
