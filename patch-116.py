# PATCH-116: Card fixo fino, infos extras no perfil
# O card da propria posicao fica igual aos outros da lista.
# Faltam X ELO, percentil, progresso da patente e compartilhar
# vao pro fim do perfil ao clicar no proprio card.
# Exige o patch-115.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
CSS=os.path.join(R,'public','style.css')
A1="""var posAnt=window.rankingPosAnterior;var setaPos='';if(posAnt&&posAnt!==pos){setaPos=pos<posAnt?' <span class="ranking-seta-sobe">▲'+(posAnt-pos)+'</span>':' <span class="ranking-seta-desce">▼'+(pos-posAnt)+'</span>';}"""
A2="""var posAnt=window.rankingPosAnterior;"""
B1="""var acima=null;for(var ai=0;ai<lista.length;ai++){if(lista[ai].e>elo&&(acima===null||lista[ai].e<acima))acima=lista[ai].e;}var faltam=acima===null?0:Math.ceil(acima-elo+1);var patObj=typeof obterPatente=='function'?obterPatente(elo):null;var pat=patObj?patObj.nomeCompleto:'';var proxPat=typeof obterProximaPatente=='function'?obterProximaPatente(elo):null;var progPat=typeof obterProgresso=='function'?Math.round(obterProgresso(elo)):0;var proxTier=null;if(typeof PATENTES!='undefined'&&patObj){for(var pi=0;pi<PATENTES.length-1;pi++){if(PATENTES[pi].nome===patObj.nome){proxTier=PATENTES[pi+1].nome;break;}}}"""
B2="""var patObj=typeof obterPatente=='function'?obterPatente(elo):null;var pat=patObj?patObj.nomeCompleto:'';"""
C1="""<span class="ranking-pos">'+pos+'º</span>'+setaPos+rankingAvatarHtml"""
C2="""<span class="ranking-pos">'+pos+'º</span>'+rankingAvatarHtml"""
D1="""</span><span class="ranking-faltam">'+(acima===null?'👑 Você está no topo!':'Faltam '+faltam+' ELO pra passar o '+(pos-1)+'º colocado')+'</span>'+(lista.length>1&&pos<=Math.ceil(lista.length/2)?'<span class="ranking-percentil">📊 Entre os '+Math.ceil(pos/lista.length*100)+'% melhores • '+lista.length+' jogadores</span>':'')+'<span class="ranking-progresso"><span class="ranking-progresso-fill" style="width:'+progPat+'%"></span></span><span class="ranking-progresso-txt">'+(proxTier?patObj.nome+' → '+proxTier+' • '+progPat+'%':'👑 Patente máxima')+'</span></span><span class="ranking-elo">'+elo+'<span class="ranking-elo-label">ELO</span></span></div><button class="ranking-compartilhar" onclick="compartilharPosicao('+pos+','+elo+')">📤 Compartilhar minha posição</button>'"""
D2="""</span></span><span class="ranking-elo">'+elo+'<span class="ranking-elo-label">ELO</span></span></div>'"""
E1="""function dados(o){"""
E2="""function infoPosicao(o){if(typeof currentUser=='undefined'||!currentUser||nome.toLowerCase()!==currentUser.toLowerCase())return[];var lista=window._rankingJogadores||[];var elo=numSeguro(o.rankPoints);var pos=1,acima=null;for(var i=0;i<lista.length;i++){if(lista[i].e>elo){pos++;if(acima===null||lista[i].e<acima)acima=lista[i].e;}}var patObj=typeof obterPatente=='function'?obterPatente(elo):null;var proxTier=null;if(typeof PATENTES!='undefined'&&patObj){for(var pi=0;pi<PATENTES.length-1;pi++){if(PATENTES[pi].nome===patObj.nome){proxTier=PATENTES[pi+1].nome;break;}}}var prog=typeof obterProgresso=='function'?Math.round(obterProgresso(elo)):0;var linhas=[{label:'Posição',value:pos+'º de '+Math.max(lista.length,1)}];linhas.push({label:'Próximo colocado',value:acima===null?'👑 Você está no topo!':'Faltam '+Math.ceil(acima-elo+1)+' ELO pra passar o '+(pos-1)+'º'});if(lista.length>1&&pos<=Math.ceil(lista.length/2))linhas.push({label:'Percentil',value:'📊 Entre os '+Math.ceil(pos/lista.length*100)+'% melhores'});linhas.push({label:'Progresso da patente',value:proxTier?patObj.nome+' → '+proxTier+' • '+prog+'%':'👑 Patente máxima'});return linhas;}function dados(o){"""
F1="""].concat(dadosExtrasPerfil(o)).concat(comparacao(o));"""
F2="""].concat(dadosExtrasPerfil(o)).concat(infoPosicao(o)).concat(comparacao(o));"""
G1="""if(comDesafio&&nome.toLowerCase()!==(currentUser||'').toLowerCase()){var bt=document.createElement('button');bt.textContent='⚔️ Desafiar '+nome;"""
G2="""if(typeof currentUser!='undefined'&&currentUser&&nome.toLowerCase()===currentUser.toLowerCase()){var listaC=window._rankingJogadores||[];var eloC=0,posC=1;for(var ci=0;ci<listaC.length;ci++){if(listaC[ci].n.toLowerCase()===currentUser.toLowerCase())eloC=listaC[ci].e;}for(var cj=0;cj<listaC.length;cj++){if(listaC[cj].e>eloC)posC++;}var bs=document.createElement('button');bs.className='ranking-compartilhar';bs.textContent='📤 Compartilhar minha posição';bs.onclick=function(){compartilharPosicao(posC,eloC);};content.appendChild(bs);}if(comDesafio&&nome.toLowerCase()!==(currentUser||'').toLowerCase()){var bt=document.createElement('button');bt.textContent='⚔️ Desafiar '+nome;"""
H1="""    .ranking-faltam{color:#ffd700;font-size:12px;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ranking-percentil{color:#b8a99a;font-size:12px;font-weight:700}
    .ranking-progresso{display:block;height:6px;background:rgba(255,215,140,0.15);border-radius:999px;overflow:hidden;margin-top:5px}
    .ranking-progresso-fill{display:block;height:100%;background:linear-gradient(90deg,#d4a373,#ffd700);border-radius:999px}
    .ranking-progresso-txt{color:#b8a99a;font-size:11px;font-weight:700}
"""
H2=""
I1="""    .ranking-seta-sobe{color:#10b981;font-weight:900;font-size:13px}
    .ranking-seta-desce{color:#e94560;font-weight:900;font-size:13px}
"""
I2=""
try:
    js=open(JS,encoding='utf-8').read()
    css=open(CSS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler os arquivos -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'function infoPosicao(o){' in js:
    print('PATCH-116 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2,'js'),('B',B1,B2,'js'),('C',C1,C2,'js'),('D',D1,D2,'js'),('E',E1,E2,'js'),('F',F1,F2,'js'),('G',G1,G2,'js'),('H',H1,H2,'css'),('I',I1,I2,'css')]
ck=[(n,(js if t=='js' else css).count(a)) for n,a,b,t in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
shutil.copy2(CSS,CSS+'.bak_'+ts);print('Backup:',CSS+'.bak_'+ts)
for n,a,b,t in pares:
    if t=='js':js=js.replace(a,b)
    else:css=css.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
open(CSS,'w',encoding='utf-8').write(css)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    shutil.copy2(CSS+'.bak_'+ts,CSS)
    sys.exit(1)
print('PATCH-116 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
print('style.css linhas:',len(css.splitlines()))
