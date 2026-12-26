<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Mi Radar</title>
<style>
:root{--bg:#0a0a0f;--card:#14141c;--card2:#1b1b26;--line:#26263a;--txt:#eaeaf2;--dim:#9a9ab0;--accent:#8b7bff;--accent2:#5ad1ff;--green:#36d399;--orange:#f5a524;--red:#ff5d6c}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:var(--bg);color:var(--txt);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;padding:0 0 90px}
header{padding:22px 18px 10px}
.brand{display:flex;align-items:center;gap:10px}
.logo{width:34px;height:34px;border-radius:10px;background:conic-gradient(from 210deg,var(--accent),var(--accent2),var(--accent));display:grid;place-items:center;font-size:18px}
h1{font-size:20px;margin:0;letter-spacing:.5px;font-weight:800}
.sub{color:var(--dim);font-size:12px;margin-top:2px}
.stamp{display:inline-block;margin:10px 18px 0;padding:4px 10px;border:1px solid var(--line);border-radius:20px;color:var(--accent2);font-size:11px;background:var(--card)}
.tabs{display:flex;gap:6px;padding:14px 14px 6px;overflow-x:auto}
.tab{flex:0 0 auto;padding:9px 16px;border-radius:12px;background:var(--card);color:var(--dim);font-size:13px;font-weight:700;border:1px solid var(--line)}
.tab.on{background:var(--accent);color:#0a0a0f;border-color:var(--accent)}
.wrap{padding:6px 14px}
.panel{display:none}.panel.on{display:block}
.sec{font-size:13px;color:var(--dim);font-weight:700;margin:16px 2px 8px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;margin-bottom:12px}
.row{display:flex;justify-content:space-between;align-items:center;gap:10px}
.vph{font-size:22px;font-weight:800;color:var(--accent2)}
.vph small{font-size:12px;color:var(--dim);font-weight:600}
.imp{font-size:12px;color:var(--dim);text-align:right}
.txt{font-size:14px;line-height:1.45;color:#cfcfe0;margin-top:8px}
.bar{height:6px;border-radius:6px;background:var(--card2);margin-top:10px;overflow:hidden}
.bar>i{display:block;height:100%;background:linear-gradient(90deg,var(--accent),var(--accent2))}
a.ver{color:var(--accent2);text-decoration:none;font-size:12px;font-weight:700}
.sem{display:flex;align-items:center;gap:12px;padding:12px 4px;border-bottom:1px solid var(--line)}
.sem:last-child{border:0}
.dot{width:12px;height:12px;border-radius:50%;flex:0 0 auto}
.g{background:var(--green)}.o{background:var(--orange)}.r{background:var(--red)}
.sem .name{flex:1;font-size:14px;font-weight:600}
.sem .n{color:var(--dim);font-size:13px}
.msg{color:var(--dim);font-size:14px;line-height:1.6;text-align:center;padding:30px 10px}
.foot{text-align:center;color:var(--dim);font-size:11px;padding:22px 18px 0;line-height:1.6}
</style></head>
<body>
<header><div class="brand"><div class="logo">📡</div><div><h1>MI RADAR</h1><div class="sub">Virales · vistas/hora · auditoría</div></div></div></header>
<span class="stamp" id="stamp">● Cargando…</span>
<div class="tabs"><div class="tab on" data-t="radar">🚀 Radar</div><div class="tab" data-t="sem">🚦 Semáforo</div><div class="tab" data-t="aud">🩺 Auditoría</div></div>
<div class="wrap">
<div class="panel on" id="radar"><div class="msg" id="radarMsg">Cargando…</div></div>
<div class="panel" id="sem"><div class="msg" id="semMsg">Cargando…</div></div>
<div class="panel" id="aud"><div class="msg">Las auditorías de tus cuentas se hacen aparte, en privado. Pídeselas a Claude cuando quieras. 😉</div></div>
</div>
<div class="foot">Solo lectura · nunca publica, da me gusta ni sigue a nadie<br>Privada · para tus cuentas y las de Sandra</div>
<script>
const REPO="karmentxu86-del/buscador-virales";
document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{document.querySelectorAll('.tab').forEach(x=>x.classList.remove('on'));document.querySelectorAll('.panel').forEach(x=>x.classList.remove('on'));t.classList.add('on');document.getElementById(t.dataset.t).classList.add('on')});
function num(s){return parseFloat(String(s).replace(/[.,\s]/g,''))||0}
async function cargar(){try{const r=await fetch(`https://api.github.com/repos/${REPO}/issues?state=all&sort=created&direction=desc&per_page=15`);if(!r.ok)throw 0;const is=await r.json();const rad=is.find(i=>(i.title||"").startsWith("Virales"));if(!rad)throw 0;pintar(rad.body||"",rad.created_at)}catch(e){document.getElementById('stamp').textContent="● Aún no hay datos";document.getElementById('radarMsg').textContent="Cuando el robot cree una lista, aquí verás los virales.";document.getElementById('semMsg').textContent="—"}}
function pintar(body,fecha){const ls=body.split("\n");const secs=[];const sem=[];let act=null,eS=false;
for(const l of ls){const t=l.trim();
if(t.startsWith("### ")){const ti=t.slice(4).trim();eS=/sem[aá]foro/i.test(ti);if(!eS){act={titulo:ti,items:[]};secs.push(act)}else act=null;continue}
const m=t.match(/🚀\s*\*\*(.+?)\/h\*\*\s*·\s*(.+?)\s*vistas\s*·\s*\[ver\]\((.+?)\)/);if(m&&act){act.items.push({vph:m[1],imp:m[2],url:m[3],txt:""});continue}
if(t.startsWith(">")&&act&&act.items.length){act.items[act.items.length-1].txt=t.replace(/^>+\s*/,"");continue}
const s=t.match(/-\s*(🟢|🟠|🔴)\s*(.+?):\s*(\d+)/);if(s&&eS){sem.push({luz:s[1],nombre:s[2],n:s[3]})}}
if(fecha){const d=new Date(fecha);document.getElementById('stamp').textContent="● Actualizado "+d.toLocaleString('es-ES',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})}
const c=document.getElementById('radar');c.innerHTML="";if(!secs.length)c.innerHTML='<div class="msg">Ahora mismo no hay virales grandes. Vuelve más tarde.</div>';
for(const se of secs){const h=document.createElement('div');h.className="sec";h.textContent=se.titulo+" · subiendo ahora";c.appendChild(h);const mx=Math.max(...se.items.map(i=>num(i.vph)),1);for(const it of se.items){const w=Math.round(num(it.vph)/mx*100);const ca=document.createElement('div');ca.className="card";ca.innerHTML=`<div class="row"><div class="vph">${it.vph}<small> /h</small></div><div class="imp">${it.imp} vistas<br><a class="ver" href="${it.url}" target="_blank">ver ›</a></div></div><div class="bar"><i style="width:${w}%"></i></div>`+(it.txt?`<div class="txt">${it.txt}</div>`:"");c.appendChild(ca)}}
const sc=document.getElementById('sem');sc.innerHTML="";if(!sem.length){sc.innerHTML='<div class="msg">—</div>'}else{const card=document.createElement('div');card.className="card";for(const s of sem){const cl=s.luz==="🟢"?"g":(s.luz==="🟠"?"o":"r");const row=document.createElement('div');row.className="sem";row.innerHTML=`<span class="dot ${cl}"></span><span class="name">${s.nombre}</span><span class="n">${s.luz} ${s.n} hoy</span>`;card.appendChild(row)}sc.appendChild(card);const lg=document.createElement('div');lg.className="foot";lg.textContent="🟢 vivo (hasta 4) · 🟠 cuidado (hasta 10) · 🔴 quemado";sc.appendChild(lg)}}
cargar();
</script></body></html>
