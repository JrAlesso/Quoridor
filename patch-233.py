# PATCH-233: Natal detalhado + efeito continuo
# Desenho proprio, neve/luzes sempre animando.
# Exige o patch-232.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
DESENHO="""
function desenharNatal(ctx,skin,x,y,rad){
  var t=Date.now()/1000;
  ctx.save();ctx.beginPath();ctx.arc(x,y,rad,0,Math.PI*2);ctx.clip();
  if(skin.id==='natal_arvore'){
    ctx.fillStyle='#5d3a1a';ctx.fillRect(x-rad*0.12,y+rad*0.45,rad*0.24,rad*0.4);
    [[0,-0.75,0.42],[-0.08,-0.25,0.62],[0.05,0.28,0.82]].forEach(function(c){
      ctx.fillStyle='#14663a';ctx.beginPath();
      ctx.moveTo(x+c[0]*rad,y+c[1]*rad-rad*0.45);
      ctx.lineTo(x+(c[0]-c[2])*rad,y+(c[1]+0.45)*rad);
      ctx.lineTo(x+(c[0]+c[2])*rad,y+(c[1]+0.45)*rad);
      ctx.closePath();ctx.fill();
    });
    var cores=['#ffd700','#ff5252','#40c4ff','#ff80ab','#b9f6ca'];
    for(var i=0;i<14;i++){
      var ly=y-rad*0.75+(i/13)*rad*1.35;
      var lx=x+Math.sin(i*2.4)*rad*(0.15+(i/13)*0.5);
      ctx.globalAlpha=0.55+0.45*Math.sin(t*4+i*1.7);
      ctx.fillStyle=cores[i%5];ctx.beginPath();ctx.arc(lx,ly,Math.max(1.4,rad*0.09),0,Math.PI*2);ctx.fill();
    }
    ctx.globalAlpha=1;ctx.fillStyle='#ffd700';
    ctx.font='bold '+(rad*0.55)+'px Arial';ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.fillText('★',x,y-rad*0.82);
  }else if(skin.id==='natal_neve'){
    ctx.fillStyle='#ffffff';ctx.beginPath();ctx.arc(x,y+rad*0.42,rad*0.52,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(x,y-rad*0.38,rad*0.38,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#263238';
    ctx.beginPath();ctx.arc(x-rad*0.14,y-rad*0.46,rad*0.05,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(x+rad*0.14,y-rad*0.46,rad*0.05,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#ff7043';ctx.beginPath();
    ctx.moveTo(x,y-rad*0.36);ctx.lineTo(x+rad*0.34,y-rad*0.28);ctx.lineTo(x,y-rad*0.24);ctx.closePath();ctx.fill();
    ctx.fillStyle='#c62828';ctx.fillRect(x-rad*0.36,y-rad*0.08,rad*0.72,rad*0.18);
    ctx.fillRect(x+rad*0.14,y+rad*0.08,rad*0.2,rad*0.42);
    ctx.fillStyle='#263238';
    [0.32,0.55].forEach(function(dy){ctx.beginPath();ctx.arc(x,y+rad*dy,rad*0.055,0,Math.PI*2);ctx.fill();});
  }else{
    ctx.fillStyle='#f2c49b';ctx.beginPath();ctx.arc(x,y-rad*0.05,rad*0.5,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#ffffff';ctx.beginPath();ctx.arc(x,y+rad*0.42,rad*0.52,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(x-rad*0.3,y+rad*0.18,rad*0.3,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(x+rad*0.3,y+rad*0.18,rad*0.3,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#c62828';ctx.beginPath();
    ctx.moveTo(x-rad*0.55,y-rad*0.38);ctx.quadraticCurveTo(x,y-rad*1.25,x+rad*0.62,y-rad*0.62);
    ctx.quadraticCurveTo(x+rad*0.2,y-rad*0.5,x-rad*0.55,y-rad*0.38);ctx.fill();
    ctx.fillStyle='#ffffff';ctx.fillRect(x-rad*0.58,y-rad*0.46,rad*1.16,rad*0.2);
    ctx.beginPath();ctx.arc(x+rad*0.62,y-rad*0.58,rad*0.16,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#263238';
    ctx.beginPath();ctx.arc(x-rad*0.18,y-rad*0.14,rad*0.055,0,Math.PI*2);ctx.fill();
    ctx.beginPath();ctx.arc(x+rad*0.18,y-rad*0.14,rad*0.055,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#e88f7a';ctx.beginPath();ctx.arc(x,y+rad*0.02,rad*0.1,0,Math.PI*2);ctx.fill();
  }
  ctx.fillStyle='rgba(255,255,255,0.95)';
  for(var j=0;j<9;j++){
    var sx=x-rad+(((j*41)%(rad*2))+t*7)%(rad*2);
    var sy=y-rad+(((j*59)%(rad*2))+t*16)%(rad*2);
    ctx.beginPath();ctx.arc(sx,sy,Math.max(1,rad*0.06),0,Math.PI*2);ctx.fill();
  }
  ctx.restore();
}
"""
A1="""function drawFlagPreview(canvas, skin) {"""
A2=DESENHO+"""
function drawFlagPreview(canvas, skin) {"""
B1="""    ctx.font = '20px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(skin.emoji, x, y + 1);"""
B2="""    if(skin.categoria==='eventos'){desenharNatal(ctx,skin,x,y,rad);return;}
    ctx.font = '20px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(skin.emoji, x, y + 1);"""
C1="""    ctx.font = (rad * 1.4) + 'px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(skin.emoji, x, y);"""
C2="""    if(skin.categoria==='eventos'){desenharNatal(ctx,skin,x,y,rad);}
    else{
      ctx.font = (rad * 1.4) + 'px Arial';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(skin.emoji, x, y);
    }"""
D1="""        if (sk && (sk.raridade === 'lendaria' || sk.raridade === 'rara')) needDraw = true;"""
D2="""        if (sk && (sk.raridade === 'lendaria' || sk.raridade === 'rara' || sk.categoria === 'eventos' || sk.efeito)) needDraw = true;"""
E1="""          if (_sk && (_sk.raridade === 'lendaria' || _sk.raridade === 'rara')) { needDraw = true; break; }"""
E2="""          if (_sk && (_sk.raridade === 'lendaria' || _sk.raridade === 'rara' || _sk.categoria === 'eventos' || _sk.efeito)) { needDraw = true; break; }"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'desenharNatal' in js:
    print('PATCH-233 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2),('D',D1,D2),('E',E1,E2)]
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
print('PATCH-233 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
