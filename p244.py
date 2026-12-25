# PATCH-244: Engrenagem de configuracoes
# - Botao ⚙️ fixo no header, antes do sino (nivel/sino nao mudam de lugar relativo)
# - Card ⚙️ Configuracoes: som, vibracao, pedidos de amizade, desafios
# - Salvo por conta em localStorage quoridor_config_<currentUser>
# - tocarNotif respeita som/vibracao; vigias respeitam pedidos/desafios
import sys, shutil, subprocess, datetime, os

R = sys.argv[1] if len(sys.argv) > 1 else '.'
JS = os.path.join(R, 'script.js')

GEAR = """    // ENGRENAGEM: configuracoes do jogador (patch-244)
    window.configJogo = function(chave){
      try{
        var _c = JSON.parse(localStorage.getItem('quoridor_config_' + ((typeof currentUser !== 'undefined' && currentUser) || '')) || '{}');
        return _c[chave] !== false;
      }catch(e){ return true; }
    };
    (function(){
      var gear = document.createElement('button'); gear.id = 'engrenagem-config'; gear.textContent = '⚙️';
      gear.style.cssText = 'position:relative;width:30px;height:30px;border-radius:9px;border:2px solid rgba(212,163,115,0.55);background:rgba(26,20,16,0.95);font-size:14px;cursor:pointer;display:none;flex:0 0 auto;margin-left:auto;margin-right:8px;align-self:center';
      var ov = document.createElement('div'); ov.id = 'config-overlay';
      ov.style.cssText = 'position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,0.65);display:none;align-items:center;justify-content:center;padding:18px;box-sizing:border-box';
      var opcoes = [
        ['som', '🔊 Som das notificações'],
        ['vibracao', '📳 Vibração'],
        ['pedidosAmizade', '👥 Receber pedidos de amizade'],
        ['desafios', '⚔️ Receber desafios']
      ];
      ov.innerHTML = '<div style="width:100%;max-width:380px;max-height:80vh;overflow:auto;background:#1a1410;border:2px solid rgba(212,163,115,0.55);border-radius:16px;padding:18px;color:#f0e6d3">'
        + '<h2 style="margin:0 0 12px;font-size:19px">⚙️ Configurações</h2>'
        + opcoes.map(function(o){
            return '<label style="display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px;margin:0 0 8px;border-radius:10px;border:1px solid rgba(212,163,115,0.4);background:rgba(255,255,255,0.04);cursor:pointer;font-size:15px">'
              + '<span>' + o[1] + '</span>'
              + '<input type="checkbox" data-config="' + o[0] + '" style="width:22px;height:22px;accent-color:#ffd700;cursor:pointer;flex:0 0 auto">'
              + '</label>';
          }).join('')
        + '<button id="config-fechar" style="width:100%;margin-top:6px;padding:11px;border-radius:10px;border:1px solid rgba(212,163,115,0.5);background:transparent;color:#f0e6d3;font-weight:800;cursor:pointer">Fechar</button></div>';
      document.body.appendChild(ov);
      ov.addEventListener('click', function(e){ if(e.target === ov) ov.style.display = 'none'; });
      document.getElementById('config-fechar').onclick = function(){ ov.style.display = 'none'; };
      ov.querySelectorAll('[data-config]').forEach(function(inp){
        inp.onchange = function(){
          try{
            var chave = 'quoridor_config_' + ((typeof currentUser !== 'undefined' && currentUser) || '');
            var _c = JSON.parse(localStorage.getItem(chave) || '{}');
            _c[inp.getAttribute('data-config')] = inp.checked;
            localStorage.setItem(chave, JSON.stringify(_c));
          }catch(e){}
        };
      });
      gear.onclick = function(){
        ov.querySelectorAll('[data-config]').forEach(function(inp){
          inp.checked = window.configJogo(inp.getAttribute('data-config'));
        });
        ov.style.display = 'flex';
      };
      function sincronizarGear(){
        var sino = document.getElementById('sino-notif');
        if(sino && sino.parentNode){
          if(gear.parentNode !== sino.parentNode || gear.nextSibling !== sino) sino.parentNode.insertBefore(gear, sino);
          sino.style.marginLeft = '0';
        } else if(!gear.parentNode){
          var nivel = document.getElementById('user-level');
          if(nivel && nivel.parentNode) nivel.parentNode.insertBefore(gear, nivel);
          else document.body.appendChild(gear);
        }
        gear.style.display = (typeof currentUser !== 'undefined' && currentUser) ? 'block' : 'none';
      }
      sincronizarGear();
      setInterval(sincronizarGear, 300);
    })();
"""

A1 = "    // SINO: avisos discretos no canto, sem nome.\n"
A2 = GEAR + A1

B1 = """      function tocarNotif(){
        try{if(navigator.vibrate)navigator.vibrate([120,60,120]);}catch(e){}
        try{"""
B2 = """      function tocarNotif(){
        try{if(window.configJogo('vibracao')&&navigator.vibrate)navigator.vibrate([120,60,120]);}catch(e){}
        if(!window.configJogo('som'))return;
        try{"""

C1 = "          if(b){b.textContent=pendentes.length>9?'9+':String(pendentes.length);b.style.display=pendentes.length?'inline-block':'none';}"
C2 = "          if(b){b.textContent=pendentes.length>9?'9+':String(pendentes.length);b.style.display=(pendentes.length&&window.configJogo('pedidosAmizade'))?'inline-block':'none';}"

D1 = "            if(!primeira)avisoDesafio('📩 '+(p.deNome||'Um jogador')+' te enviou um pedido de amizade.');"
D2 = "            if(!primeira&&window.configJogo('pedidosAmizade'))avisoDesafio('📩 '+(p.deNome||'Um jogador')+' te enviou um pedido de amizade.');"

E1 = "window._desafiosVistos[d.id]=true;if(typeof gameActive!='undefined'&&gameActive){recusarDesafioSeguro(d.id,'em_partida');return;}"
E2 = "window._desafiosVistos[d.id]=true;if(!window.configJogo('desafios')){recusarDesafioSeguro(d.id,'recusado');return;}if(typeof gameActive!='undefined'&&gameActive){recusarDesafioSeguro(d.id,'em_partida');return;}"

js = open(JS, encoding='utf-8').read()
if 'engrenagem-config' in js:
    print('PATCH-244 ja aplicado. Nada foi alterado.')
    sys.exit(0)

pares = [('A', A1, A2), ('B', B1, B2), ('C', C1, C2), ('D', D1, D2), ('E', E1, E2)]
for n, a, b in pares:
    print(n + ':', js.count(a))
if not all(js.count(a) == 1 for n, a, b in pares):
    print('ERRO: algum ponto nao bateu. Nada foi alterado.')
    sys.exit(1)

ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copy2(JS, JS + '.bak_' + ts)
print('Backup:', JS + '.bak_' + ts)
for n, a, b in pares:
    js = js.replace(a, b)
open(JS, 'w', encoding='utf-8').write(js)

if subprocess.run(['node', '--check', JS]).returncode != 0:
    shutil.copy2(JS + '.bak_' + ts, JS)
    print('ERRO sintaxe, restaurado')
    sys.exit(1)
print('PATCH-244 aplicado. node --check: OK')
print('script.js linhas:', len(js.splitlines()))
