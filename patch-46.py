# PATCH-46: Classificacao - patente com a cor dela
# O nome da patente na linha ganha a cor da patente (bronze, prata,
# ouro... ate imortal com brilho). So visual. Exige o patch-45.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js');CS=os.path.join(R,'public','style.css')
A1="""pat=typeof obterPatente=='function'?obterPatente(p.e).nomeCompleto:''"""
A2=r"""patObj=typeof obterPatente=='function'?obterPatente(p.e):null,pat=patObj?patObj.nomeCompleto:'',patClasse=patObj?' pat-'+patObj.nome.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f-]/g,''):''"""
B1="""(pat?pat+' • ':'')"""
B2="""(pat?'<span class="ranking-patente'+patClasse+'">'+pat+'</span> • ':'')"""
C1="""    .ranking-top3 .ranking-avatar{box-shadow:0 0 0 2px #cd7f32}"""
C2=C1+"""
    .ranking-patente{font-weight:800}
    .pat-bronze{color:#cd7f32}
    .pat-prata{color:#c0c0c0}
    .pat-ouro{color:#ffd700}
    .pat-platina{color:#4fe3c1}
    .pat-diamante{color:#5ec8ff}
    .pat-mestre{color:#b388ff}
    .pat-graomestre{color:#ff5c7a}
    .pat-lenda{color:#ff9f43}
    .pat-mito{color:#e84fd8}
    .pat-epico{color:#7c8cff}
    .pat-lendario{color:#ffb300;text-shadow:0 0 8px rgba(255,179,0,0.55)}
    .pat-imortal{color:#ffffff;text-shadow:0 0 10px rgba(255,255,255,0.75)}"""
try:
    js=open(JS,encoding='utf-8').read();cs=open(CS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if A2 in js and B2 in js and C2 in cs:
    print('PATCH-46 ja aplicado. Nada foi alterado.');sys.exit(0)
ck=[('A',js.count(A1)),('B',js.count(B1)),('C',cs.count(C1))]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for f in(JS,CS):shutil.copy2(f,f+'.bak_'+ts);print('Backup:',f+'.bak_'+ts)
js=js.replace(A1,A2).replace(B1,B2);cs=cs.replace(C1,C2)
open(JS,'w',encoding='utf-8').write(js);open(CS,'w',encoding='utf-8').write(cs)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    for f in(JS,CS):shutil.copy2(f+'.bak_'+ts,f)
    sys.exit(1)
print('PATCH-46 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
