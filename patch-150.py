# PATCH-150: Limpeza de codigo morto
# Remove 10 funcoes nunca chamadas e 3 classes CSS orfas.
# Conferido: cada nome aparece 1 vez, so na definicao.
# Exige o patch-149.
import sys,shutil,subprocess,datetime,os,re
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
CSS=os.path.join(R,'public','style.css')
MORTAS=['hashPassword','cloneWalls','tryMove','canWinNow','canWinNextL','lerEstilo','salvarEstilo','lerDerrotas','salvarDerrotas','analisarRelogio','piorRespostaPossivel']
try:
    js=open(JS,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function hashPassword' not in js:
    print('PATCH-150 ja aplicado. Nada foi alterado.');sys.exit(0)
for n in MORTAS:
    c=len(re.findall(r'\b'+n+r'\b',js))
    print(n+':',c)
    if c!=1:
        print('ERRO:',n,'aparece',c,'vezes. Nada foi alterado.');sys.exit(1)
def remover_funcao(texto,nome):
    m=re.search(r'[ \t]*function '+nome+r'\s*\(',texto)
    if not m:return texto,False
    i=texto.index('{',m.start())
    prof=0
    for j in range(i,len(texto)):
        if texto[j]=='{':prof+=1
        elif texto[j]=='}':
            prof-=1
            if prof==0:
                fim=j+1
                if fim<len(texto) and texto[fim]=='\n':fim+=1
                return texto[:m.start()]+texto[fim:],True
    return texto,False
novo=js
for n in MORTAS:
    novo,ok=remover_funcao(novo,n)
    if not ok:
        print('ERRO: nao achei o fim de',n);sys.exit(1)
linhas_css=[l for l in css.splitlines(True) if not any(c in l for c in ['.sala-codigo','.sala-jogadores','.sala-opcao'])]
novo_css=''.join(linhas_css)
print('CSS removidas:',len(css.splitlines())-len(novo_css.splitlines()),'linhas')
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in [JS,CSS]:
    shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
open(JS,'w',encoding='utf-8').write(novo)
open(CSS,'w',encoding='utf-8').write(novo_css)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in [JS,CSS]:shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-150 aplicado. node --check: OK')
print('script.js linhas:',len(novo.splitlines()),'antes:',len(js.splitlines()))
