"""Trilingual page for ARA 1226 (EN default, PT, ES): factory-funnel layout."""
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 1226 — Industrial Production Consultant</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:radial-gradient(900px 520px at 8% -10%,#0c4a6e,transparent),radial-gradient(820px 520px at 112% 112%,#164e63,transparent),#030d18;color:#e0f2fe}
.wrap{max-width:1180px;margin:auto;padding:22px}header{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between}
.pill{display:inline-flex;flex-wrap:wrap;gap:6px;background:rgba(186,230,253,.08);border:1px solid rgba(186,230,253,.2);border-radius:999px;padding:6px;backdrop-filter:blur(12px)}
.pill button{border:0;border-radius:999px;padding:8px 16px;background:transparent;color:#bae6fd;font-weight:700;cursor:pointer}
.pill button.on{background:linear-gradient(90deg,#7dd3fc,#38bdf8);color:#082f49}
h1{font-size:clamp(30px,5vw,52px);margin:18px 0 4px}.sub{color:#a5d8f5;max-width:760px;line-height:1.55}
.grid{display:grid;grid-template-columns:1.2fr 1fr;gap:18px;margin-top:22px}@media(max-width:860px){.grid{grid-template-columns:1fr}}
.card{background:rgba(186,230,253,.06);border:1px solid rgba(186,230,253,.16);border-radius:26px;padding:22px;backdrop-filter:blur(14px);min-width:0}
.funnel{display:flex;flex-direction:column;align-items:center;gap:8px;margin-top:8px}
.seg{border:0;cursor:pointer;color:#082f49;font-weight:800;border-radius:14px;padding:12px 10px;min-width:150px;max-width:100%;
background:linear-gradient(90deg,#bae6fd,#38bdf8);box-shadow:0 0 22px rgba(56,189,248,.35);transition:filter .15s}
.seg:hover{filter:brightness(1.12)}.seg.sel{outline:3px solid #e0f2fe;outline-offset:2px}
.seg.bottle{background:linear-gradient(90deg,#fda4af,#fb7185);color:#4c0519;box-shadow:0 0 26px rgba(251,113,133,.55)}
.seg small{display:block;font-weight:600;opacity:.85}
.arrow{color:#7dd3fc;font-size:18px;line-height:1}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:14px}
.kpi{background:rgba(186,230,253,.06);border:1px solid rgba(186,230,253,.14);border-radius:20px;padding:16px;min-width:0}
.kpi b{font-size:clamp(22px,3vw,30px);display:block;overflow-wrap:anywhere}.kpi span{color:#a5d8f5;font-size:12px;text-transform:uppercase;letter-spacing:.08em}
.detail{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:14px;padding:14px 16px;border-radius:16px;background:rgba(3,13,24,.45);border:1px solid rgba(186,230,253,.18);line-height:1.5}
.sugg{margin:10px 0;padding:13px 16px;border-radius:16px;background:rgba(186,230,253,.06);border-left:5px solid #38bdf8;line-height:1.55}
.sugg.p1{border-left-color:#fb7185}.sugg.p2{border-left-color:#facc15}
input[type=range]{width:100%;accent-color:#38bdf8}
textarea{width:100%;min-height:150px;border-radius:16px;border:1px solid rgba(186,230,253,.25);background:#020a14;color:#e0f2fe;padding:14px;font-family:monospace}
.btn{border:0;border-radius:999px;padding:12px 22px;font-weight:800;background:linear-gradient(90deg,#7dd3fc,#38bdf8);color:#082f49;cursor:pointer;margin-top:12px}
.note{color:#8fc7e8;font-size:14px;line-height:1.55;margin-top:16px}
</style></head><body><div class="wrap">
<header><div class="pill"><strong style="padding:8px 10px">ARA 1226</strong></div>
<nav class="pill"><button data-lang="en">EN</button><button data-lang="pt">PT</button><button data-lang="es">ES</button></nav></header>
<h1 data-i18n="title"></h1><p class="sub" data-i18n="subtitle"></p>
<div class="grid">
<section class="card"><h2 data-i18n="funnel"></h2><div class="funnel" id="funnel"></div>
<p class="note" data-i18n="funnelhint"></p>
<label class="note" for="demand"><span data-i18n="demandlabel"></span>: <strong id="demandval"></strong></label>
<input type="range" id="demand" min="10" max="200" step="1" value="60"></section>
<section class="card"><h2 data-i18n="indicators"></h2><div class="kpis">
<div class="kpi"><span data-i18n="linecap"></span><b id="k-line">–</b></div>
<div class="kpi"><span data-i18n="bottleneck"></span><b id="k-bottle">–</b></div>
<div class="kpi"><span data-i18n="takt"></span><b id="k-takt">–</b></div>
<div class="kpi"><span data-i18n="demandkpi"></span><b id="k-demand">–</b></div></div>
<p id="verdict" class="note"></p><p id="whatif" class="note"></p>
<h2 data-i18n="selected"></h2><div class="detail" id="detail"></div></section>
</div>
<section class="card" style="margin-top:18px"><h2 data-i18n="suggestions"></h2><div id="sugg"></div></section>
<section class="card" style="margin-top:18px"><h2 data-i18n="try"></h2><p class="note" data-i18n="tryhint"></p>
<textarea id="input"></textarea><br><button class="btn" id="run" data-i18n="analyze"></button><p id="msg" class="note"></p></section>
<p class="note" data-i18n="limits"></p></div>
<script>
const I18N={
en:{title:"Industrial Production Consultant",subtitle:"Find the factory bottleneck: effective capacity, utilization and prioritized improvements for every station — private and offline.",funnel:"Line funnel",funnelhint:"Each segment's width is the station's effective capacity. The narrow rose segment chokes the whole line. Click a segment for details; drag demand to test scenarios.",indicators:"Line indicators",linecap:"Line capacity /h",bottleneck:"Bottleneck",takt:"Takt (s/unit)",demandkpi:"Demand /h",stations:"Stations",capacity:"capacity",utilization:"utilization",cycle:"cycle",machines:"machines",availability:"availability",scrap:"scrap",suggestions:"Prioritized suggestions",try:"Diagnose your line",tryhint:"Paste JSON like the example (stations with cycle_s, machines, availability_pct, scrap_pct, plus demand_per_hour) and analyze locally.",analyze:"Diagnose",limits:"Honest limits: a local arithmetic diagnosis from the numbers you provide. It does not replace professional industrial engineering or consulting, time-and-motion studies, or safety analysis.",ok:"Diagnosis updated.",err:"Invalid JSON or stations.",perhour:"/h",demandlabel:"Demand scenario (units/hour)",selected:"Selected station",whatif:"One extra machine/operator at the bottleneck lifts the line to",meets:"The line meets demand.",misses:"The line misses demand by"},
pt:{title:"Consultor de Produção Industrial",subtitle:"Encontre o gargalo da fábrica: capacidade efetiva, utilização e melhorias priorizadas por estação — privado e offline.",funnel:"Funil da linha",funnelhint:"A largura de cada segmento é a capacidade efetiva da estação. O segmento rosa estreito trava a linha inteira. Clique num segmento para detalhes; arraste a demanda para testar cenários.",indicators:"Indicadores da linha",linecap:"Capacidade da linha /h",bottleneck:"Gargalo",takt:"Takt (s/unidade)",demandkpi:"Demanda /h",stations:"Estações",capacity:"capacidade",utilization:"utilização",cycle:"ciclo",machines:"máquinas",availability:"disponibilidade",scrap:"refugo",suggestions:"Sugestões priorizadas",try:"Diagnostique sua linha",tryhint:"Cole JSON como o exemplo (estações com cycle_s, machines, availability_pct, scrap_pct, mais demand_per_hour) e analise localmente.",analyze:"Diagnosticar",limits:"Limites honestos: diagnóstico aritmético local a partir dos números que você fornece. Não substitui engenharia industrial ou consultoria profissional, estudos de tempos e métodos, nem análise de segurança.",ok:"Diagnóstico atualizado.",err:"JSON ou estações inválidos.",perhour:"/h",demandlabel:"Cenário de demanda (unidades/hora)",selected:"Estação selecionada",whatif:"Uma máquina/operador a mais no gargalo eleva a linha a",meets:"A linha atende à demanda.",misses:"Faltam para a demanda"},
es:{title:"Consultor de Producción Industrial",subtitle:"Encuentra el cuello de botella de la fábrica: capacidad efectiva, utilización y mejoras priorizadas por estación — privado y sin conexión.",funnel:"Embudo de la línea",funnelhint:"El ancho de cada segmento es la capacidad efectiva de la estación. El segmento rosa estrecho frena toda la línea. Haz clic en un segmento para ver detalles; arrastra la demanda para probar escenarios.",indicators:"Indicadores de la línea",linecap:"Capacidad de la línea /h",bottleneck:"Cuello de botella",takt:"Takt (s/unidad)",demandkpi:"Demanda /h",stations:"Estaciones",capacity:"capacidad",utilization:"utilización",cycle:"ciclo",machines:"máquinas",availability:"disponibilidad",scrap:"desecho",suggestions:"Sugerencias priorizadas",try:"Diagnostica tu línea",tryhint:"Pega JSON como el ejemplo (estaciones con cycle_s, machines, availability_pct, scrap_pct, más demand_per_hour) y analiza localmente.",analyze:"Diagnosticar",limits:"Límites honestos: diagnóstico aritmético local a partir de los números que aportas. No sustituye la ingeniería industrial ni la consultoría profesional, los estudios de tiempos y métodos, ni el análisis de seguridad.",ok:"Diagnóstico actualizado.",err:"JSON o estaciones no válidos.",perhour:"/h",demandlabel:"Escenario de demanda (unidades/hora)",selected:"Estación seleccionada",whatif:"Una máquina/operador más en el cuello de botella eleva la línea a",meets:"La línea cubre la demanda.",misses:"Faltan para la demanda"}};
let lang=localStorage.getItem("ara1226-lang")||"en"; if(!I18N[lang])lang="en";
let data=null,sel=null;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function demandVal(){return +document.getElementById("demand").value;}
function apply(){document.documentElement.lang=lang==="pt"?"pt-BR":lang;
 document.querySelectorAll("[data-i18n]").forEach(e=>e.textContent=I18N[lang][e.dataset.i18n]);
 document.querySelectorAll("[data-lang]").forEach(b=>b.classList.toggle("on",b.dataset.lang===lang));
 if(data)render();}
function render(){const d=data,t=I18N[lang],dem=demandVal();
 if(sel===null)sel=d.bottleneck;
 const max=Math.max(...d.stations.map(s=>s.capacity_per_hour),dem);
 document.getElementById("demandval").textContent=dem+t.perhour;
 document.getElementById("funnel").innerHTML=d.stations.map((s,i)=>
  (i?'<div class="arrow">▼</div>':"")+
  '<button class="seg'+(s.is_bottleneck?" bottle":"")+(s.name===sel?" sel":"")+'" data-name="'+esc(s.name)+
  '" style="width:'+Math.max(26,s.capacity_per_hour/max*100)+'%">'+esc(s.name)+
  '<small>'+s.capacity_per_hour+t.perhour+' · '+t.utilization+' '+(dem/s.capacity_per_hour*100).toFixed(1)+'%</small></button>').join("");
 document.getElementById("k-line").textContent=d.line_capacity_per_hour+t.perhour;
 document.getElementById("k-bottle").textContent=d.bottleneck;
 document.getElementById("k-takt").textContent=(3600/dem).toFixed(1);
 document.getElementById("k-demand").textContent=dem+t.perhour;
 document.getElementById("verdict").textContent=d.line_capacity_per_hour>=dem?t.meets:
  t.misses+" "+(dem-d.line_capacity_per_hour).toFixed(1)+t.perhour+".";
 document.getElementById("whatif").textContent=t.whatif+" "+d.what_if_extra_machine.new_line_capacity_per_hour+
  t.perhour+" (+"+d.what_if_extra_machine.gain_pct+"%).";
 const s=d.stations.find(x=>x.name===sel)||d.stations[0];
 document.getElementById("detail").innerHTML="<strong>"+esc(s.name)+"</strong><span>"+t.capacity+" "+
  s.capacity_per_hour+t.perhour+"</span><span>"+t.cycle+" "+s.cycle_s+"s</span><span>"+s.machines+" "+
  t.machines+"</span><span>"+t.availability+" "+s.availability_pct+"%</span><span>"+t.scrap+" "+s.scrap_pct+"%</span>";
 document.getElementById("sugg").innerHTML=d.suggestions.map(g=>
  '<div class="sugg p'+g.priority+'"><strong>['+g.priority+']</strong> '+esc(g.messages[lang])+"</div>").join("");
 document.querySelectorAll(".seg").forEach(e=>e.onclick=()=>{sel=e.dataset.name;render();});}
document.querySelectorAll("[data-lang]").forEach(b=>b.onclick=()=>{lang=b.dataset.lang;localStorage.setItem("ara1226-lang",lang);apply();});
document.getElementById("demand").oninput=()=>{if(data)render();};
document.getElementById("run").onclick=async()=>{try{const r=await fetch("/api/diagnostico",{method:"POST",headers:{"Content-Type":"application/json"},body:document.getElementById("input").value});
 if(!r.ok)throw 0; data=await r.json(); sel=null;
 document.getElementById("demand").value=Math.min(200,Math.max(10,Math.round(data.demand_per_hour)));
 render(); document.getElementById("msg").textContent=I18N[lang].ok;}
 catch(e){document.getElementById("msg").textContent=I18N[lang].err;}};
fetch("/api/demo").then(r=>r.json()).then(d=>{data=d;apply();});
document.getElementById("input").value=JSON.stringify({demand_per_hour:60,shift_hours:8,stations:[
 {name:"Cutting",cycle_s:45,machines:2,availability_pct:92,scrap_pct:1},
 {name:"Painting",cycle_s:120,machines:2,availability_pct:85,scrap_pct:3}]},null,2);
apply();
</script></body></html>
"""
