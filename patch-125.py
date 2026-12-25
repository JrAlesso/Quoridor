# PATCH-125: Amigos - busca profissional
# Secao "Adicionar amigo" com campo limpo em largura total,
# texto curto sem cortar e resultado com respiro.
# Exige o patch-124.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
HTML=os.path.join(R,'public','index.html')
CSS=os.path.join(R,'public','style.css')
A1="""<div class="ranking-busca-wrap"><input id="amigos-busca" type="text" placeholder="🔎 Buscar jogador pra adicionar..." autocomplete="off"></div><div id="amigos-busca-resultado"></div>"""
A2="""<div class="amigos-secao">➕ Adicionar amigo</div><div class="amigos-busca-wrap"><span class="amigos-busca-icone">🔎</span><input id="amigos-busca" type="text" placeholder="Nome do jogador" autocomplete="off"></div><div id="amigos-busca-resultado"></div>"""
B1="""    #btn-close-amigos{margin-top:14px;"""
B2="""    .amigos-busca-wrap{display:flex;align-items:center;gap:8px;background:rgba(255,215,140,0.08);border:1px solid rgba(212,163,115,0.35);border-radius:14px;padding:0 14px;margin:6px 0 10px;box-sizing:border-box}
    .amigos-busca-wrap:focus-within{border-color:#d4a373}
    .amigos-busca-icone{font-size:15px;opacity:0.8}
    #amigos-busca{flex:1;min-width:0;background:none;border:none;color:#f0e6d3;font-size:15px;padding:13px 0;outline:none;box-sizing:border-box}
    #amigos-busca::placeholder{color:#b8a99a}
    #amigos-busca-resultado{display:flex;flex-direction:column;gap:8px}
    #amigos-busca-resultado:not(:empty){margin-bottom:12px}
    #btn-close-amigos{margin-top:14px;"""
try:
    html=open(HTML,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'amigos-busca-wrap' in html:
    print('PATCH-125 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'html'),('B',B1,B2,'css')]
conteudo={'html':html,'css':css}
ck=[(n,conteudo[t].count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in [HTML,CSS]:
    shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
for n,a,b,t in pares:conteudo[t]=conteudo[t].replace(a,b)
open(HTML,'w',encoding='utf-8').write(conteudo['html'])
open(CSS,'w',encoding='utf-8').write(conteudo['css'])
print('PATCH-125 aplicado.')
print('style.css linhas:',len(conteudo['css'].splitlines()))
