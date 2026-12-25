# PATCH-126: Amigos - confirmar remocao + buscar por ID
# Remover amigo pede confirmacao com o nome. A busca acha
# pelo nome ou pelo ID do jogador (uid do perfil).
# Exige o patch-125.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
HTML=os.path.join(R,'public','index.html')
A1="""placeholder="Nome do jogador" """
A2="""placeholder="Nome ou ID do jogador" """
B1="""var achados=lista.filter(function(p){return p.n.toLowerCase().indexOf(termo)>=0&&p.n.toLowerCase()!==(currentUser||'').toLowerCase();}).slice(0,5);"""
B2="""var achados=lista.filter(function(p){return (p.n.toLowerCase().indexOf(termo)>=0||String(p.uid).toLowerCase().indexOf(termo)>=0)&&p.n.toLowerCase()!==(currentUser||'').toLowerCase();}).slice(0,5);"""
C1="""<button class="amigo-btn recusar" data-acao="remover" data-id="'+a.id+'">Remover</button>"""
C2="""<button class="amigo-btn recusar" data-acao="remover" data-id="'+a.id+'" data-nome="'+escHtml(o.nome)+'">Remover</button>"""
D1="""if(acao==='desafiar'){closeAmigos();desafiarJogador(nome);return;}b.disabled=true;"""
D2="""if(acao==='desafiar'){closeAmigos();desafiarJogador(nome);return;}if(acao==='remover'&&!confirm('Remover '+(nome||'este jogador')+' dos seus amigos?'))return;b.disabled=true;"""
try:
    js=open(JS,encoding='utf-8').read()
    html=open(HTML,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'Nome ou ID do jogador' in html:
    print('PATCH-126 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'js'),('C',C1,C2,'js'),('D',D1,D2,'js')]
conteudo={'js':js,'html':html}
ck=[(n,conteudo[t].count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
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
print('PATCH-126 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
