const $ = id => document.getElementById(id);
async function api(path, method="GET", body=null) {
  const opts = {method, headers: {"Content-Type":"application/json"}};
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(path, opts);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || data.message || "Request failed");
  return data;
}
let toastTimer;
function notify(msg) {
  $("toast").textContent = msg; $("toast").classList.add("show");
  clearTimeout(toastTimer); toastTimer = setTimeout(()=>$("toast").classList.remove("show"), 2600);
}
function render(s) {
  const service=s.service;
  $("status").textContent=service.status[0].toUpperCase()+service.status.slice(1);
  $("status").className="status"+(service.status==="healthy"?"":" bad");
  $("version").textContent="Release "+service.version;
  $("checks").textContent=service.checks;
  $("failures").textContent=service.failures;
  $("recoveries").textContent=service.recoveries;
  $("autoHeal").checked=service.auto_heal;
  $("currentStrategy").textContent=service.strategy.replace("-"," ").replace(/\b\w/g,c=>c.toUpperCase());
  const score=service.checks===0?100:Math.max(0,Math.round(100*(service.checks-service.failures)/service.checks));
  $("uptime").textContent=score+"%"; $("uptimeBar").style.width=score+"%";
  $("deployments").innerHTML=s.deployments.map(d=>`<div class="entry"><b>${escapeHtml(d.version)} · ${escapeHtml(d.strategy)}</b><small>${escapeHtml(d.created_at)} · ${escapeHtml(d.note||"Release")}</small></div>`).join("");
  $("events").innerHTML=s.events.map(e=>`<div class="entry"><b><i class="event-dot ${escapeHtml(e.kind)}"></i>${escapeHtml(e.message)}</b><small>${escapeHtml(e.time)}</small></div>`).join("");
}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function refresh(){try{render(await api("/api/state"));}catch(e){notify(e.message);}}
async function deploy(){try{const r=await api("/api/deploy","POST",{strategy:$("strategy").value,note:$("note").value||"Manual release"});render(r.state);notify(r.message);}catch(e){notify(e.message);}}
async function injectFailure(){try{const r=await api("/api/failure","POST");render(r.state);$("result").textContent="Failure injected. Run a health check to trigger recovery.";notify(r.message);}catch(e){notify(e.message);}}
async function healthCheck(){try{const r=await api("/api/health-check","POST");render(r.state);$("result").textContent=r.message;notify(r.message);}catch(e){$("result").textContent=e.message;notify(e.message);await refresh();}}
async function toggleHeal(){try{const r=await api("/api/auto-heal","POST",{enabled:$("autoHeal").checked});render(r.state);notify("Automatic recovery setting updated.");}catch(e){notify(e.message);}}
async function rollback(){try{const r=await api("/api/rollback","POST");render(r.state);notify(r.message);}catch(e){notify(e.message);}}
refresh();
