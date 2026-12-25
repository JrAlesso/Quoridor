# PATCH-223: Trofeus na posicao certa
# Classificacao: abaixo da sequencia, acima do grafico.
# Perfil: acima das medalhas. Clicar mostra a temporada.
# Exige o patch-222.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""{label:'🎖️ Conquista da Arena',value:o.conquistaEquipada||'Nenhuma equipada'},{label:'🏆 Troféus da Arena',value:(Array.isArray(o.trofeusArena)&&o.trofeusArena.length)?o.trofeusArena.map(function(t){return '🏆 T'+t;}).join('  '):'Nenhum ainda'}"""
A2="""{label:'🎖️ Conquista da Arena',value:o.conquistaEquipada||'Nenhuma equipada'}"""
B1="""{label:'Maior sequência',value:ms+' vitória'+(ms===1?'':'s')},{label:'📈 Evolução do ELO',grafico:o}"""
B2="""{label:'Maior sequência',value:ms+' vitória'+(ms===1?'':'s')},{label:'🏆 Troféus da Arena',trofeus:o},{label:'📈 Evolução do ELO',grafico:o}"""
C1="""if(arr[i].grafico){it.style.flexDirection='column';it.style.alignItems='stretch';var gw=document.createElement('div');gw.innerHTML=graficoEloHtml(arr[i].grafico);it.appendChild(gw);}"""
C2="""if(arr[i].grafico){it.style.flexDirection='column';it.style.alignItems='stretch';var gw=document.createElement('div');gw.innerHTML=graficoEloHtml(arr[i].grafico);it.appendChild(gw);}else if(arr[i].trofeus){var tw=document.createElement('span');tw.className='value';var ta=Array.isArray(arr[i].trofeus.trofeusArena)?arr[i].trofeus.trofeusArena:[];if(!ta.length)tw.textContent='Nenhum ainda';ta.forEach(function(temp){var tb=document.createElement('button');tb.textContent='🏆';tb.style.cssText='background:rgba(255,215,0,0.12);border:2px solid #ffd700;border-radius:10px;padding:2px 8px;font-size:20px;cursor:pointer;margin-left:6px';tb.onclick=function(){window.avisoJogo('🏆 Campeão da Arena — Temporada '+temp);};tw.appendChild(tb);});it.appendChild(tw);}"""
D1="""      renderMedalsInProfile(list, stats);"""
D2="""      (function(){
        var item=document.createElement('div');item.className='profile-item';
        var ta=Array.isArray(stats.trofeusArena)?stats.trofeusArena:[];
        item.innerHTML='<span class="stat-label"><span class="info-icon">i</span>🏆 Troféus da Arena</span><span class="stat-value" id="perfil-trofeus-arena">'+(ta.length?'':'Nenhum ainda')+'</span><div class="stat-desc">Um troféu por temporada vencida na Arena. Toca num troféu pra ver a temporada.</div>';
        list.appendChild(item);
        var caixa=item.querySelector('#perfil-trofeus-arena');
        ta.forEach(function(temp){
          var tb=document.createElement('button');tb.textContent='🏆';
          tb.style.cssText='background:rgba(255,215,0,0.12);border:2px solid #ffd700;border-radius:10px;padding:2px 8px;font-size:20px;cursor:pointer;margin-left:6px';
          tb.onclick=function(e){e.stopPropagation();window.avisoJogo('🏆 Campeão da Arena — Temporada '+temp);};
          caixa.appendChild(tb);
        });
      })();
      renderMedalsInProfile(list, stats);"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'perfil-trofeus-arena' in js:
    print('PATCH-223 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2)]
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
print('PATCH-223 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
