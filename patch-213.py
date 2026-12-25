# PATCH-213: Aviso da Arena some depois de lido
# Exige o patch-212.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""          var avisos=[];
          if(t.fim){"""
A2="""          var avisos=[];
          var _chave='';
          if(t.fim&&Date.now()>=t.fim-86400000-3*86400000)_chave='agendamento-'+(t.numero||1);
          if(a.finalista1&&a.finalista2&&(currentUser===a.finalista1||currentUser===a.finalista2))_chave='convocacao-'+(a.temporada||1);
          var _lido='';try{_lido=localStorage.getItem('quoridor_arena_aviso_visto_'+currentUser)||'';}catch(e){}
          var _mostrar=!!_chave&&_lido!==_chave;
          if(_mostrar){try{localStorage.setItem('quoridor_arena_aviso_visto_'+currentUser,_chave);}catch(e){}}
          if(t.fim&&_mostrar){"""
B1="""          if(a.finalista1&&a.finalista2&&(currentUser===a.finalista1||currentUser===a.finalista2)){
            avisos.push('🏆 <b>Você foi convocado pra final da Arena!</b> Combine o horário com o outro finalista.');
          }"""
B2="""          if(_mostrar&&a.finalista1&&a.finalista2&&(currentUser===a.finalista1||currentUser===a.finalista2)){
            avisos.push('🏆 <b>Você foi convocado pra final da Arena!</b> Combine o horário com o outro finalista.');
          }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'quoridor_arena_aviso_visto_' in js:
    print('PATCH-213 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2)]
for n,a,b in pares:print(n+':',js.count(a))
if not all(js.count(a)==1 for n,a,b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-213 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
