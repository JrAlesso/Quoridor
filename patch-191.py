# PATCH-191: Grafico do ELO no perfil
# Linha dourada depois das estatisticas, antes das
# ultimas partidas. Usa o historico ja guardado.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""{label:'Últimas partidas (antiga → recente)',value:ultimasBolinhas(o)}"""
A2="""{label:'📈 Evolução do ELO',grafico:o},{label:'Últimas partidas (antiga → recente)',value:ultimasBolinhas(o)}"""
B1="""content.innerHTML='';content.scrollTop=0;for(var i=0;i<arr.length;i++){var it=document.createElement('div');it.className='inspect-item';var lb=document.createElement('span');lb.className='label';lb.textContent=arr[i].label;var vl=document.createElement('span');vl.className='value';vl.textContent=arr[i].value;it.appendChild(lb);it.appendChild(vl);content.appendChild(it);}"""
B2="""content.innerHTML='';content.scrollTop=0;for(var i=0;i<arr.length;i++){var it=document.createElement('div');it.className='inspect-item';var lb=document.createElement('span');lb.className='label';lb.textContent=arr[i].label;it.appendChild(lb);if(arr[i].grafico){it.style.flexDirection='column';it.style.alignItems='stretch';var gw=document.createElement('div');gw.innerHTML=graficoEloHtml(arr[i].grafico);it.appendChild(gw);}else{var vl=document.createElement('span');vl.className='value';vl.textContent=arr[i].value;it.appendChild(vl);}content.appendChild(it);}"""
C1="""    function dadosExtrasPerfil(o){"""
C2="""    function graficoEloHtml(o){
      var hist=Array.isArray(o.history)?o.history.slice(0,20):[];
      if(hist.length<2)return '<div style="color:#b8a99a;font-size:12px;padding:6px 0">Jogue mais partidas online pra ver a linha do ELO.</div>';
      var atual=numSeguro(o.rankPoints),valores=[atual],resultados=[];
      for(var i=0;i<hist.length;i++){var p=numSeguro(hist[i]&&hist[i].points);resultados.push(hist[i]&&hist[i].result);valores.push(Math.max(0,valores[valores.length-1]-p));}
      valores.reverse();resultados.reverse();
      var min=Math.min.apply(null,valores),max=Math.max.apply(null,valores);
      if(max-min<10){max+=5;min=Math.max(0,min-5);}
      var W=300,H=90,pts=valores.map(function(v,i){var x=8+i*(W-16)/(valores.length-1);var y=8+(max-v)/(max-min)*(H-16);return [x,y];});
      var linha=pts.map(function(p){return p[0].toFixed(1)+','+p[1].toFixed(1);}).join(' ');
      var bolas=pts.slice(1).map(function(p,i){return '<circle cx="'+p[0].toFixed(1)+'" cy="'+p[1].toFixed(1)+'" r="3.5" fill="'+(resultados[i]==='Vitória'?'#4caf50':'#e53935')+'"/>';}).join('');
      return '<svg viewBox="0 0 '+W+' '+H+'" style="width:100%;background:#241a12;border-radius:10px;margin-top:6px"><polyline points="'+linha+'" fill="none" stroke="#ffd700" stroke-width="2.5" stroke-linejoin="round"/>'+bolas+'</svg><div style="display:flex;justify-content:space-between;color:#b8a99a;font-size:11px;margin-top:2px"><span>'+Math.round(valores[0])+' ELO</span><span>últimas '+hist.length+' partidas</span><span>'+Math.round(atual)+' ELO</span></div>';
    }
    function dadosExtrasPerfil(o){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'graficoEloHtml' in js:
    print('PATCH-191 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
ck=[(n,js.count(a)) for n,a,b in pares]
for n,c in ck:print(n+':',c)
if not all(c==1 for n,c in ck):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.');sys.exit(1)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS,JS+'.bak_'+ts);print('Backup:',JS+'.bak_'+ts)
for n,a,b in pares:js=js.replace(a,b)
open(JS,'w',encoding='utf-8').write(js)
if subprocess.run(['node','--check',JS]).returncode!=0:
    print('ERRO de sintaxe. Restaurando...')
    shutil.copy2(JS+'.bak_'+ts,JS)
    sys.exit(1)
print('PATCH-191 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
