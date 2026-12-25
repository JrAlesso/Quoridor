# PATCH-228: Titulo 3o na aba Classificacao
# Card Titulos > aba Classificacao: equipar quando quiser.
# Exige o patch-227.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        else list.innerHTML = '<div class="history-empty" style="color:#b8a99a;padding:30px 0;text-align:center;">Em breve</div>';"""
A2="""        else if (currentTitlesTab === 'classificacao') {
            var _stA=(typeof getStats==='function')?getStats():{};
            if(_stA.tituloArena){
                var _usando=_stA.equippedTitle===_stA.tituloArena;
                list.innerHTML='<div style="background:rgba(255,215,0,0.08);border:2px solid #ffd700;border-radius:14px;padding:16px;text-align:center"><div style="font-size:34px">🥉</div><div style="color:#ffd700;font-weight:bold;font-size:17px;margin:6px 0">'+_stA.tituloArena+'</div><div style="color:#b8a99a;font-size:13px;margin-bottom:12px">Título único do 3º lugar da temporada</div><button id="equipar-titulo-arena" style="background:'+(_usando?'rgba(255,215,0,0.25)':'#d4a373')+';border:none;border-radius:10px;padding:10px 22px;font-weight:bold;font-size:15px;cursor:pointer;color:#1a120b">'+(_usando?'✅ Usando':'Usar')+'</button></div>';
                document.getElementById('equipar-titulo-arena').onclick=function(){
                    var st=getStats();st.equippedTitle=st.tituloArena;
                    if(typeof saveStats==='function')saveStats(st);
                    renderCurrentTitlesTab();
                };
            }else{
                list.innerHTML='<div class="history-empty" style="color:#b8a99a;padding:30px 0;text-align:center;">Termine uma temporada em 3º lugar pra ganhar o título único da Arena.</div>';
            }
        }
        else list.innerHTML = '<div class="history-empty" style="color:#b8a99a;padding:30px 0;text-align:center;">Em breve</div>';"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'equipar-titulo-arena' in js:
    print('PATCH-228 ja aplicado. Nada foi alterado.');sys.exit(0)
print('A:',js.count(A1))
if js.count(A1)!=1:
    print('ERRO: o ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
js=js.replace(A1,A2)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-228 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
