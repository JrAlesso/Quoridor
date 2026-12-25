# PATCH-138: Tocar no amigo abre o perfil
# Linha do amigo clicavel abre o mesmo perfil da
# Classificacao. Botoes continuam funcionando sozinhos.
# Exige o patch-137.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
CSS=os.path.join(R,'public','style.css')
A1="""return '<div class="amigo-row">'+rankingAvatarHtml(o.nome,"""
A2="""return '<div class="amigo-row" data-nome="'+escHtml(o.nome)+'">'+rankingAvatarHtml(o.nome,"""
B1="""    function acaoAmigos(ev){"""
B2="""    document.addEventListener('click',function(ev){var row=ev.target.closest?ev.target.closest('.amigo-row'):null;if(!row)return;if(ev.target.closest('button'))return;var nome=row.getAttribute('data-nome');if(nome&&typeof openInspectRanking==='function')openInspectRanking(nome);});
    function acaoAmigos(ev){"""
C1="""    .amigo-row{display:flex;"""
C2="""    .amigo-row{cursor:pointer;display:flex;"""
try:
    js=open(JS,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if "closest('.amigo-row')" in js:
    print('PATCH-138 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'js'),('B',B1,B2,'js'),('C',C1,C2,'css')]
conteudo={'js':js,'css':css}
ck=[(n,conteudo[t].count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in [JS,CSS]:
    shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
for n,a,b,t in pares:conteudo[t]=conteudo[t].replace(a,b)
open(JS,'w',encoding='utf-8').write(conteudo['js'])
open(CSS,'w',encoding='utf-8').write(conteudo['css'])
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in [JS,CSS]:shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-138 aplicado. node --check: OK')
print('script.js linhas:',len(conteudo['js'].splitlines()))
