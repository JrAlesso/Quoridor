# PATCH-211: Lobby agrupado
# Modos de Jogo / Social / Conquistas, com setinha.
# Exige o patch-210.
import sys,shutil,subprocess,datetime,os
R=sys.argv[1] if len(sys.argv)>1 else '.'
JS=os.path.join(R,'script.js')
A1="""    function abrirArena(){"""
A2="""    (function agruparLobby(){
      var modos=document.querySelector('.modos');if(!modos||document.getElementById('lobby-grupos'))return;
      var grupos=[
        {nome:'🎮 Modos de Jogo',ids:['btn-online','btn-2p','btn-vs-ia','btn-arena']},
        {nome:'👥 Social',ids:['btn-amigos','btn-chat','btn-guilda','btn-moderacao']},
        {nome:'🏆 Conquistas e Coleção',ids:['btn-ranking','btn-trofeus','btn-titulos','btn-medalhas','btn-skins']}
      ];
      var salvo={};
      try{salvo=JSON.parse(localStorage.getItem('quoridor_lobby_grupos')||'{}');}catch(e){}
      grupos.forEach(function(g,i){
        var cab=document.createElement('button');
        cab.type='button';cab.className='lobby-grupo-cab';
        if(i===0)cab.id='lobby-grupos';
        cab.style.cssText='width:100%;display:flex;justify-content:space-between;align-items:center;background:rgba(255,215,0,0.08);border:1px solid rgba(212,163,115,0.45);color:#ffd700;border-radius:12px;padding:13px 14px;font-weight:bold;font-size:15px;cursor:pointer;margin:10px 0 8px';
        var aberto=salvo[g.nome]!==undefined?!!salvo[g.nome]:i===0;
        var corpo=document.createElement('div');
        corpo.style.display=aberto?'block':'none';
        cab.innerHTML='<span>'+g.nome+'</span><span>'+(aberto?'🔼':'🔽')+'</span>';
        cab.onclick=function(){
          aberto=!aberto;
          corpo.style.display=aberto?'block':'none';
          cab.innerHTML='<span>'+g.nome+'</span><span>'+(aberto?'🔼':'🔽')+'</span>';
          salvo[g.nome]=aberto;
          try{localStorage.setItem('quoridor_lobby_grupos',JSON.stringify(salvo));}catch(e){}
        };
        modos.appendChild(cab);modos.appendChild(corpo);
        g.ids.forEach(function(id){
          var el=document.getElementById(id);
          if(el)corpo.appendChild(el);
        });
      });
    })();
    function abrirArena(){"""
try:
    js=open(JS,encoding='utf-8').read()
except Exception as e:
    print('ERRO: nao consegui ler script.js -',e);print('Rode na pasta do projeto.');sys.exit(1)
if 'agruparLobby' in js:
    print('PATCH-211 ja aplicado. Nada foi alterado.');sys.exit(0)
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
print('PATCH-211 aplicado. node --check: OK')
print('script.js linhas:',len(js.splitlines()))
