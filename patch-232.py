# PATCH-232: Natal profissional
# Fundo escuro degradê, aro dourado, neve. Sem fundo branco.
# Exige o patch-231.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(x, y, rad, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#cccccc';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.font = '20px Arial';"""
A2="""    var _ev=skin.categoria==='eventos';
    if(_ev){
      var _g=ctx.createRadialGradient(x-rad*0.3,y-rad*0.35,rad*0.05,x,y,rad);
      _g.addColorStop(0,skin.cor1);_g.addColorStop(1,skin.cor2);
      ctx.fillStyle=_g;
    }else ctx.fillStyle='#ffffff';
    ctx.beginPath();
    ctx.arc(x, y, rad, 0, Math.PI * 2);
    ctx.fill();
    if(_ev){
      ctx.save();ctx.beginPath();ctx.arc(x,y,rad,0,Math.PI*2);ctx.clip();
      ctx.fillStyle='rgba(255,255,255,0.9)';
      [[-8,-6,1.4],[6,-9,1.1],[9,4,1.3],[-9,6,1],[-2,10,1.2],[3,-3,0.9]].forEach(function(s){
        ctx.beginPath();ctx.arc(x+s[0],y+s[1],s[2],0,Math.PI*2);ctx.fill();
      });
      ctx.restore();
    }
    ctx.strokeStyle = _ev?'#ffd700':'#cccccc';
    ctx.lineWidth = _ev?2:1;
    ctx.beginPath();ctx.arc(x,y,rad,0,Math.PI*2);ctx.stroke();
    ctx.font = '20px Arial';"""
B1="""    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(x, y, rad, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = active ? 'rgba(255,255,255,0.6)' : 'rgba(0,0,0,0.2)';
    ctx.lineWidth = 1;"""
B2="""    var _ev2=skin.categoria==='eventos';
    if(_ev2){
      var _g2=ctx.createRadialGradient(x-rad*0.3,y-rad*0.35,rad*0.05,x,y,rad);
      _g2.addColorStop(0,skin.cor1);_g2.addColorStop(1,skin.cor2);
      ctx.fillStyle=_g2;
    }else ctx.fillStyle='#ffffff';
    ctx.beginPath();
    ctx.arc(x, y, rad, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
    if(_ev2){
      ctx.save();ctx.beginPath();ctx.arc(x,y,rad,0,Math.PI*2);ctx.clip();
      ctx.fillStyle='rgba(255,255,255,0.9)';
      var _t=Date.now()/900;
      for(var _i=0;_i<7;_i++){
        var _sx=x-rad+(((_i*37)%(rad*2))+_t*6)%(rad*2);
        var _sy=y-rad+(((_i*53)%(rad*2))+_t*14)%(rad*2);
        ctx.beginPath();ctx.arc(_sx,_sy,Math.max(1,rad*0.07),0,Math.PI*2);ctx.fill();
      }
      ctx.restore();
    }
    ctx.strokeStyle = _ev2?'#ffd700':(active ? 'rgba(255,255,255,0.6)' : 'rgba(0,0,0,0.2)');
    ctx.lineWidth = _ev2?2:1;"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if '_ev2' in js:
    print('PATCH-232 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-232 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
