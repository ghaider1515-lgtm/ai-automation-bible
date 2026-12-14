"use strict";
const el = id => document.getElementById(id);
const out = document.querySelector("output");
let key = "", job = "", epoch = 0;
function reset(){
  epoch++; key = job = el("key").value = out.textContent = el("account").textContent = "";
  el("tools").hidden = el("resume").hidden = true;
  el("run").disabled = false;
}
async function api(path, session, body) {
  const headers = {Authorization:"Bearer " + key};
  const opts = {headers};
  if(body){
    headers["Content-Type"]="application/json";
    Object.assign(opts,{method:"POST",body:JSON.stringify(body)});
  }
  const res = await fetch("/api/" + path, opts);
  if(!res.ok) throw Error(res.status === 429 ? "Check plan or allowance" : "Check key or service");
  const data = await res.json();
  if(session !== epoch) throw Error("Closed");
  return data;
}
async function plan(session){
  const p = await api("plan",session);
  el("account").textContent =
    p.shop + " · " + p.used + "/" + p.limit + " jobs · $" +
    (p.sandbox_usd_cents/100).toFixed(2) + " simulated";
  el("tools").hidden=false;
}
el("clear").onclick = reset;
el("plan").onclick = async () => {
  const secret = el("key").value.trim();
  reset(); key=secret;
  const session=epoch;
  try{await plan(session)}catch(e){if(session===epoch) out.textContent=e.message}
};
async function submit(fresh){
  const session=epoch;
  if(fresh) job=crypto.randomUUID();
  el("resume").hidden=el("run").disabled=true;
  out.textContent="Waiting for worker…";
  try{
    let r=await api("jobs",session,{id:job,sku:"TR-4"});
    await plan(session);
    for(let i=0; i<30 && !["done","dead"].includes(r.state); i++){
      await new Promise(resolve=>setTimeout(resolve,400));
      if(session!==epoch) return;
      r=await api("jobs/"+job,session);
    }
    if(r.state==="dead") {out.textContent="Held for operator"; return}
    if(r.state!=="done") throw Error("Still queued. Check worker.");
    const a=r.report;
    out.textContent=[a.description,a.category+" · "+a.available+" available",
      ...Object.entries(a.topics).map(([k,v])=>k+" · "+v),a.status].join("\n");
  }catch(e){
    if(session===epoch){
      out.textContent=e.message;
      el("resume").hidden=false;
    }
  }finally{if(session===epoch) el("run").disabled=false}
}
el("run").onclick=()=>submit(true);
el("resume").onclick=()=>submit(false);
