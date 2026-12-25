# PATCH-217: Visao aerea do tabuleiro
# Espectador ve a final ao vivo, sem tocar em nada.
# Exige o patch-216.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""              var sala=null;
              s.forEach(function(doc){var v=doc.data()||{};var nomes=[v.jogador1,v.jogador2];if(a.finalista1&&a.finalista2&&nomes.indexOf(a.finalista1)>=0&&nomes.indexOf(a.finalista2)>=0)sala=v;});
              if(!sala){window.avisoJogo('🏟️ Teu lugar está garantido! A final ainda não começou.');return;}
              var placar=sala.placar||[0,0];
              window.avisoJogo('👁️ Final ao vivo: '+a.finalista1+' '+(placar[0]||0)+' × '+(placar[1]||0)+' '+a.finalista2+' — rodada '+(sala.rodada||1)+' de 3.');"""
A2="""              var sala=null,salaId=null;
              s.forEach(function(doc){var v=doc.data()||{};var nomes=[v.jogador1,v.jogador2];if(a.finalista1&&a.finalista2&&nomes.indexOf(a.finalista1)>=0&&nomes.indexOf(a.finalista2)>=0){sala=v;salaId=doc.id;}});
              if(!sala){window.avisoJogo('🏟️ Teu lugar está garantido! A final ainda não começou.');return;}
              abrirVisaoAerea(salaId,a);"""
B1="""    function abrirArena(){"""
B2="""    function abrirVisaoAerea(salaId,arena){
      var ov=document.getElementById('visao-aerea-overlay');
      if(!ov){
        ov=document.createElement('div');ov.id='visao-aerea-overlay';
        ov.style.cssText='position:fixed;inset:0;background:rgba(0,0,0,0.88);z-index:9999;display:none;align-items:center;justify-content:center;padding:16px';
        ov.innerHTML='<div style="width:100%;max-width:400px;background:#1a1410;border:2px solid rgba(212,163,115,0.55);border-radius:16px;padding:16px;color:#f0e6d3;text-align:center"><div id="visao-aerea-titulo" style="font-weight:bold;color:#ffd700;margin-bottom:4px">🏟️ Final ao vivo</div><div id="visao-aerea-olho" style="color:#b8a99a;font-size:13px;margin-bottom:10px">👁️</div><canvas id="visao-aerea-canvas" width="360" height="360" style="width:100%;max-width:360px;background:#241a12;border-radius:12px"></canvas><button id="visao-aerea-fechar" style="width:100%;margin-top:14px;padding:11px;border-radius:10px;border:1px solid rgba(212,163,115,0.5);background:transparent;color:#f0e6d3;font-weight:800;cursor:pointer">Fechar</button></div>';
        document.body.appendChild(ov);
        document.getElementById('visao-aerea-fechar').onclick=function(){
          ov.style.display='none';
          if(window._visaoAereaOff){window._visaoAereaOff();window._visaoAereaOff=null;}
        };
      }
      ov.style.display='flex';
      var total=(arena.torcida1||[]).length+(arena.torcida2||[]).length+(arena.plateia||[]).length;
      document.getElementById('visao-aerea-olho').textContent='👁️ '+total+'/120 espectadores';
      if(window._visaoAereaOff)window._visaoAereaOff();
      window._visaoAereaOff=db.collection('salas').doc(salaId).onSnapshot(function(d){
        var v=d.exists?(d.data()||{}):{};
        var placar=v.placar||[0,0];
        document.getElementById('visao-aerea-titulo').textContent='🏟️ '+(v.jogador1||arena.finalista1)+' '+(placar[0]||0)+' × '+(placar[1]||0)+' '+(v.jogador2||arena.finalista2)+' • rodada '+(v.rodada||1)+' de 3';
        desenharVisaoAerea(v);
      },function(){});
    }
    function desenharVisaoAerea(v){
      var cv=document.getElementById('visao-aerea-canvas');if(!cv)return;
      var ctx=cv.getContext('2d');var W=360,cel=W/9;
      ctx.clearRect(0,0,W,W);
      ctx.fillStyle='#241a12';ctx.fillRect(0,0,W,W);
      for(var r=0;r<9;r++)for(var c=0;c<9;c++){
        ctx.fillStyle=(r+c)%2?'#2e2117':'#3a2a1c';
        ctx.fillRect(c*cel+2,r*cel+2,cel-4,cel-4);
      }
      ctx.fillStyle='#d4a373';
      (v.paredesH||[]).forEach(function(w){
        var r=(w&&typeof w.r==='number')?w.r:(Array.isArray(w)?w[0]:-1);
        var c=(w&&typeof w.c==='number')?w.c:(Array.isArray(w)?w[1]:-1);
        if(r>=0&&c>=0)ctx.fillRect(c*cel,(r+1)*cel-4,cel*2,8);
      });
      (v.paredesV||[]).forEach(function(w){
        var r=(w&&typeof w.r==='number')?w.r:(Array.isArray(w)?w[0]:-1);
        var c=(w&&typeof w.c==='number')?w.c:(Array.isArray(w)?w[1]:-1);
        if(r>=0&&c>=0)ctx.fillRect((c+1)*cel-4,r*cel,8,cel*2);
      });
      var pos=v.posicoes||[{r:8,c:4},{r:0,c:4}];
      var cores=['#ffd700','#e53935'];
      pos.slice(0,2).forEach(function(p,i){
        var r=(p&&typeof p.r==='number')?p.r:(Array.isArray(p)?p[0]:8);
        var c=(p&&typeof p.c==='number')?p.c:(Array.isArray(p)?p[1]:4);
        ctx.beginPath();
        ctx.arc(c*cel+cel/2,r*cel+cel/2,cel*0.34,0,Math.PI*2);
        ctx.fillStyle=cores[i];ctx.fill();
        ctx.strokeStyle='#1a1410';ctx.lineWidth=3;ctx.stroke();
      });
    }
    function abrirArena(){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'abrirVisaoAerea' in js:
    print('PATCH-217 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-217 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
