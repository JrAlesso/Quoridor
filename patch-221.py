# PATCH-221: Equipar conquista da Arena
# Igual titulo, aparece no perfil.
# Exige o patch-220.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""        return '<div style="display:flex;align-items:center;gap:12px;padding:10px 12px;margin-bottom:8px;border-radius:12px;border:1px solid '+(t[3]?'rgba(255,215,0,0.55)':'rgba(212,163,115,0.2)')+';background:'+(t[3]?'rgba(255,215,0,0.08)':'rgba(255,255,255,0.02)')+';opacity:'+(t[3]?'1':'0.55')+'"><div style="font-size:28px">'+(t[3]?t[0]:'🔒')+'</div><div style="flex:1"><div style="color:#f0e6d3;font-weight:bold;font-size:15px">'+t[1]+'</div><div style="color:#b8a99a;font-size:12px">'+t[2]+'</div></div><div style="color:'+(t[3]?'#ffd700':'#b8a99a')+';font-size:12px;font-weight:bold">'+(t[3]?'✅':t[4])+'</div></div>';"""
A2="""        var equipada=s.conquistaEquipada===t[1];
        return '<div style="display:flex;align-items:center;gap:12px;padding:10px 12px;margin-bottom:8px;border-radius:12px;border:1px solid '+(t[3]?'rgba(255,215,0,0.55)':'rgba(212,163,115,0.2)')+';background:'+(t[3]?'rgba(255,215,0,0.08)':'rgba(255,255,255,0.02)')+';opacity:'+(t[3]?'1':'0.55')+'"><div style="font-size:28px">'+(t[3]?t[0]:'🔒')+'</div><div style="flex:1"><div style="color:#f0e6d3;font-weight:bold;font-size:15px">'+t[1]+'</div><div style="color:#b8a99a;font-size:12px">'+t[2]+'</div></div>'+(t[3]?'<button data-equipar-conquista="'+t[1]+'" style="background:'+(equipada?'#4caf50':'#ffd700')+';border:none;color:#1a1410;border-radius:9px;padding:8px 10px;font-weight:bold;font-size:12px;cursor:pointer">'+(equipada?'✅ Usando':'Usar')+'</button>':'<div style="color:#b8a99a;font-size:12px;font-weight:bold">'+t[4]+'</div>')+'</div>';"""
B1="""      document.querySelectorAll('[data-trofeu-arena]').forEach(function(b){"""
B2="""      document.querySelectorAll('[data-equipar-conquista]').forEach(function(b){
        b.onclick=function(){
          var nome=b.getAttribute('data-equipar-conquista');
          var st=(typeof getStats==='function')?getStats():{};
          st.conquistaEquipada=nome;
          if(typeof saveStats==='function')saveStats();
          window.avisoJogo('🎖️ Conquista equipada: '+nome+'. Ela aparece no teu perfil!');
          abrirTrofeus();
        };
      });
      document.querySelectorAll('[data-trofeu-arena]').forEach(function(b){"""
C1="""{label:'Título',value:o.equippedTitle||'Recruta'}"""
C2="""{label:'Título',value:o.equippedTitle||'Recruta'},{label:'🎖️ Conquista da Arena',value:o.conquistaEquipada||'Nenhuma equipada'}"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'data-equipar-conquista' in js:
    print('PATCH-221 ja aplicado. Nada foi alterado.');sys.exit(0)
pares=[('A',A1,A2),('B',B1,B2),('C',C1,C2)]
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
print('PATCH-221 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
