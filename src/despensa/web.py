"""A despensa: parede caiada, prateleiras de madeira e potes de conserva
com tampa de tecido xadrez e etiqueta manuscrita. HTML/CSS/JS offline,
desenhados à mão — nenhuma fonte ou CDN externa."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 486 · Backup Local — a despensa</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#4a3018;
 background:
  radial-gradient(ellipse 340px 130px at 12% 8%,rgba(190,160,110,.20),transparent 70%),
  radial-gradient(ellipse 420px 160px at 88% 30%,rgba(190,160,110,.16),transparent 70%),
  radial-gradient(ellipse 300px 200px at 55% 95%,rgba(170,140,95,.14),transparent 70%),
  repeating-linear-gradient(0deg,#f1e5cb 0 3px,#eee0c2 3px 6px)}
.placa{width:min(640px,92vw);margin:26px auto 4px;text-align:center;position:relative;
 background:linear-gradient(180deg,#9a6a3e,#7d5229 55%,#8a5c31);
 border:3px solid #5f3d1e;border-radius:8px;padding:16px 20px 13px;
 box-shadow:0 8px 18px rgba(74,48,24,.35),inset 0 1px 0 rgba(255,235,200,.35)}
.placa:before,.placa:after{content:"";position:absolute;top:-26px;width:3px;height:26px;
 background:repeating-linear-gradient(180deg,#6b6b6b 0 4px,#3f3f3f 4px 8px)}
.placa:before{left:70px}.placa:after{right:70px}
.placa h1{margin:0;color:#f7ead0;font-size:30px;letter-spacing:3px;
 text-shadow:0 -1px 0 rgba(0,0,0,.45),0 1px 0 rgba(255,240,210,.25)}
.placa p{margin:5px 0 0;color:#ecd9b4;font-style:italic;font-size:15px}
.placa .selo{display:inline-block;margin-top:8px;background:#f7ead0;color:#7d5229;
 border-radius:20px;padding:2px 12px;font-size:12.5px;letter-spacing:1px}
.despensa{width:min(980px,96vw);margin:18px auto 0;padding:6px 26px 0}
.prateleira{position:relative;display:flex;align-items:flex-end;gap:34px;
 padding:26px 18px 0;min-height:238px;flex-wrap:wrap}
.tabua{position:absolute;left:0;right:0;bottom:-16px;height:17px;border-radius:3px;
 background:linear-gradient(180deg,#b07c48,#8a5a33 45%,#6f4525);
 box-shadow:0 7px 10px rgba(74,48,24,.35)}
.tabua:before{content:"";position:absolute;inset:3px 0 auto;height:2px;
 background:repeating-linear-gradient(90deg,rgba(70,40,15,.35) 0 60px,transparent 60px 130px)}
.mao{position:absolute;bottom:-46px;width:16px;height:30px;background:#5f3d1e;
 clip-path:polygon(0 0,100% 0,100% 22%,22% 100%,0 100%)}
.mao.esq{left:34px}.mao.dir{right:34px;transform:scaleX(-1)}
.pote{position:relative;width:132px;cursor:pointer;background:none;border:0;
 padding:0;font:inherit;transition:transform .18s}
.pote:hover{transform:translateY(-5px) rotate(-.6deg)}
.pote:focus-visible{outline:3px dashed #a33b2e;outline-offset:5px;border-radius:16px}
.tampa{position:relative;z-index:3;height:34px;margin:0 -7px;border-radius:9px 9px 5px 5px;
 border:2px solid rgba(90,50,25,.45);box-shadow:0 3px 5px rgba(74,48,24,.3);
 background:
  repeating-linear-gradient(90deg,rgba(255,255,255,.55) 0 11px,transparent 11px 22px),
  repeating-linear-gradient(0deg,rgba(255,255,255,.55) 0 11px,transparent 11px 22px),
  var(--tecido)}
.tampa:after{content:"";position:absolute;left:8px;right:8px;bottom:-7px;height:5px;
 border-radius:3px;background:repeating-linear-gradient(90deg,#b08d57 0 5px,#8a6a3c 5px 10px)}
.vidro{position:relative;height:158px;margin-top:2px;border:3px solid rgba(120,105,80,.55);
 border-top:0;border-radius:10px 10px 20px 20px;overflow:hidden;
 background:linear-gradient(100deg,rgba(255,255,255,.55) 0 12%,rgba(255,255,255,.08) 26%),
            linear-gradient(180deg,#fdf8ea,#f3e9d2)}
.conteudo{position:absolute;left:5px;right:5px;bottom:5px;border-radius:6px 6px 15px 15px;
 background:
  radial-gradient(circle 17px at 26% 30%,rgba(255,255,255,.28),transparent 70%),
  radial-gradient(circle 21px at 68% 55%,rgba(0,0,0,.16),transparent 70%),
  radial-gradient(circle 14px at 45% 78%,rgba(255,255,255,.20),transparent 70%),
  var(--doce)}
.etiqueta{position:absolute;z-index:2;left:14px;right:14px;top:52px;background:#fff8e6;
 border:1px solid #d8c49a;border-radius:3px;padding:6px 4px 5px;text-align:center;
 transform:rotate(-2.4deg);box-shadow:0 2px 4px rgba(74,48,24,.25);
 font-family:'Segoe Print','Bradley Hand','Comic Sans MS',cursive}
.etiqueta b{display:block;font-size:14.5px;color:#5a3a1e;line-height:1.15}
.etiqueta span{font-size:11.5px;color:#8a6a45}
.pote.selecionado .vidro{border-color:#a33b2e;box-shadow:0 0 0 3px rgba(163,59,46,.35)}
.vazio{align-self:center;font-style:italic;color:#8a6a45;padding:30px 6px}
.balcao{width:min(980px,96vw);margin:64px auto 40px;display:grid;
 grid-template-columns:1.15fr .85fr;gap:26px}
@media(max-width:760px){.balcao{grid-template-columns:1fr}}
.receita{background:linear-gradient(180deg,#fffaf0,#fbf1da);border:1px solid #dcc79e;
 border-radius:4px;padding:20px 22px 18px;box-shadow:0 6px 14px rgba(74,48,24,.22);
 background-image:repeating-linear-gradient(180deg,transparent 0 27px,rgba(163,59,46,.14) 27px 28px)}
.receita h2{margin:0 0 4px;font-size:20px;color:#7d2e22}
.receita p{margin:0 0 12px;font-size:14px;color:#6d4f2c}
.receita label{display:block;font-size:13px;letter-spacing:.4px;margin:10px 0 3px;color:#5a3a1e}
.receita input{width:100%;padding:8px 10px;border:1px solid #c9ae7d;border-radius:4px;
 background:rgba(255,255,255,.75);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13.5px}
.botoes{display:flex;flex-wrap:wrap;gap:9px;margin-top:16px}
button.acao{font:inherit;font-size:14.5px;cursor:pointer;border-radius:20px;padding:8px 16px;
 border:2px solid #7d5229;background:#8a5c31;color:#fbf1da;box-shadow:0 3px 0 #5f3d1e}
button.acao:active{transform:translateY(2px);box-shadow:0 1px 0 #5f3d1e}
button.acao.claro{background:#fbf1da;color:#7d5229}
.bilhete{position:relative;background:#fff8e6;border:1px solid #d8c49a;border-radius:3px;
 padding:24px 20px 18px;transform:rotate(.7deg);box-shadow:0 6px 14px rgba(74,48,24,.22);
 font-family:'Segoe Print','Bradley Hand','Comic Sans MS',cursive;min-height:220px}
.bilhete:before{content:"";position:absolute;top:-13px;left:50%;width:16px;height:30px;
 margin-left:-8px;background:linear-gradient(90deg,#c99a5b 45%,#8a6a3c 45% 55%,#c99a5b 55%);
 border-radius:3px;box-shadow:0 2px 4px rgba(74,48,24,.3)}
.bilhete h2{margin:2px 0 8px;font-size:19px;color:#5a3a1e}
.bilhete pre{white-space:pre-wrap;font-family:inherit;font-size:14.5px;line-height:1.55;margin:0}
.rodape{text-align:center;color:#8a6a45;font-style:italic;font-size:13.5px;margin:0 auto 34px;
 width:min(900px,94vw)}
</style></head><body>
<header class="placa">
 <h1>DESPENSA</h1>
 <p>ARA 486 · Backup Local — conserva de hoje, socorro de amanhã</p>
 <span class="selo">só nesta máquina · 127.0.0.1:4860 · sem nuvem</span>
</header>

<main class="despensa">
 <section class="prateleira" id="prateleira" aria-label="Snapshots guardados">
  <div class="vazio">abrindo a despensa…</div>
  <div class="tabua"></div><div class="mao esq"></div><div class="mao dir"></div>
 </section>
</main>

<section class="balcao">
 <form class="receita" id="formulario">
  <h2>Receita do backup</h2>
  <p>Guardar copia só o que mudou (hash SHA-256). Restaurar vai para uma
     pasta de ensaio e nunca sobrescreve pasta não-vazia sem confirmação.</p>
  <label for="origem">Pasta de origem</label>
  <input id="origem" placeholder="/home/voce/projeto" autocomplete="off">
  <label for="cofre">Pasta da despensa</label>
  <input id="cofre" placeholder="/home/voce/despensa-486" autocomplete="off">
  <label for="rotulo">Rótulo da conserva</label>
  <input id="rotulo" placeholder="antes da reforma" autocomplete="off">
  <label for="destino">Pasta de ensaio (restauração)</label>
  <input id="destino" placeholder="/tmp/ensaio-486" autocomplete="off">
  <div class="botoes">
   <button class="acao" type="button" id="guardar">Guardar conserva</button>
   <button class="acao claro" type="button" id="listar">Ver prateleira</button>
   <button class="acao claro" type="button" id="verificar">Conferir lacre</button>
   <button class="acao claro" type="button" id="restaurar">Ensaiar restauração</button>
  </div>
 </form>
 <aside class="bilhete"><h2 id="bilhete-titulo">Bilhete da despensa</h2>
  <pre id="bilhete">Clique num pote para ler a etiqueta.
Os dois potes da prateleira são a demo:
a segunda conserva só copiou o que mudou.</pre>
 </aside>
</section>
<p class="rodape">Objetos endereçados pelo hash SHA-256 e um manifesto por snapshot,
tudo em pastas suas. Links simbólicos não são seguidos.</p>

<script>
const CORES=[["#c0392b","#a33b2e"],["#d4820a","#b35c1e"],["#6d8f3f","#55702e"],
             ["#7d4a7e","#5f3560"],["#c2557a","#9c3d5f"],["#3f7d8f","#2e5f6d"]];
let potes=[],escolhido=null;
const $=id=>document.getElementById(id);
function bilhete(titulo,texto){$("bilhete-titulo").textContent=titulo;$("bilhete").textContent=texto;}
function desenhar(lista){
 potes=lista;const p=$("prateleira");
 p.querySelectorAll(".pote,.vazio").forEach(e=>e.remove());
 if(!lista.length){const v=document.createElement("div");v.className="vazio";
  v.textContent="prateleira vazia — guarde a primeira conserva";p.prepend(v);return;}
 lista.forEach((s,i)=>{
  const b=document.createElement("button");b.className="pote";b.type="button";
  if(escolhido===s.id)b.classList.add("selecionado");
  const [doce,tecido]=CORES[i%CORES.length];
  const cheio=s.total_bytes?Math.max(18,Math.round(140*s.bytes_copiados/s.total_bytes)):18;
  b.innerHTML=`<div class="tampa" style="--tecido:${tecido}"></div>
   <div class="vidro"><div class="conteudo" style="--doce:${doce};height:${cheio}px"></div>
   <div class="etiqueta"><b></b><span></span></div></div>`;
  b.querySelector("b").textContent=s.rotulo;
  b.querySelector("span").textContent=s.id+" · "+s.total_arquivos+" arquivos";
  b.title="Ler a etiqueta de "+s.id;
  b.onclick=()=>{escolhido=s.id;desenhar(potes);
   bilhete("Etiqueta · "+s.rotulo,
    "id: "+s.id+"\\nguardada em: "+s.criado_em+"\\norigem: "+s.origem+
    "\\narquivos: "+s.total_arquivos+" ("+s.total_bytes+" bytes)"+
    "\\ncopiados: "+s.novos_objetos+" objetos ("+s.bytes_copiados+" bytes)"+
    "\\nreutilizados: "+s.reutilizados+" ("+s.bytes_economizados+" bytes economizados)");};
  p.insertBefore(b,p.querySelector(".tabua"));
 });
}
async function chamar(rota,corpo){
 const r=await fetch(rota,{method:"POST",headers:{"Content-Type":"application/json"},
  body:JSON.stringify(corpo)});
 const d=await r.json();
 if(!r.ok)throw new Error(d.erro||("HTTP "+r.status));
 return d;
}
const campos=()=>({origem:$("origem").value.trim(),despensa:$("cofre").value.trim(),
 rotulo:$("rotulo").value.trim(),destino:$("destino").value.trim(),id:escolhido});
$("guardar").onclick=async()=>{try{const c=campos();
 const m=await chamar("/api/snapshot",c);escolhido=m.id;
 bilhete("Conserva guardada","["+m.id+"] "+m.rotulo+"\\ncopiados "+m.bytes_copiados+
  " bytes · economizados "+m.bytes_economizados+" bytes");
 desenhar(await chamar("/api/listar",c));}catch(e){bilhete("Não deu pra guardar",e.message);}};
$("listar").onclick=async()=>{try{const lista=await chamar("/api/listar",campos());
 desenhar(lista);bilhete("Prateleira",lista.length+" conserva(s) na despensa.");}
 catch(e){bilhete("Não deu pra listar",e.message);}};
$("verificar").onclick=async()=>{try{const v=await chamar("/api/verificar",campos());
 bilhete(v.integro?"Lacre íntegro":"Lacre rompido",
  v.id+" · "+v.conferidos+"/"+v.total_arquivos+" arquivos conferidos"+
  (v.integro?"":"\\nfaltando: "+v.faltando+"\\ncorrompidos: "+v.corrompidos));}
 catch(e){bilhete("Não deu pra conferir",e.message);}};
$("restaurar").onclick=async()=>{try{const r=await chamar("/api/restaurar",campos());
 bilhete("Ensaio pronto",r.arquivos_restaurados+" arquivos ("+r.bytes_restaurados+
  " bytes) restaurados em\\n"+r.destino);}
 catch(e){bilhete("Restauração recusada",e.message);}};
fetch("/api/demo").then(r=>r.json()).then(d=>{desenhar(d.snapshots);
 escolhido=d.snapshots[d.snapshots.length-1].id;desenhar(d.snapshots);})
 .catch(()=>bilhete("Despensa fechada","a demo não respondeu"));
</script></body></html>
"""


def pagina() -> str:
    return PAGINA
