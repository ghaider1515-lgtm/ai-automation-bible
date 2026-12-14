import test from "node:test";
import assert from "node:assert/strict";
import { randomBytes } from "node:crypto";
import { once } from "node:events";
import { setTimeout as wait } from "node:timers/promises";
import { nearest, parse, signature, start } from "./desk.ts";

const secret = randomBytes(32).toString("hex");
const input = {id:"ticket-7", text:"duplicate payment invoice"};

async function useDesk(check: (url:string) => Promise<void>, model = nearest) {
  const {server, base} = await start(0, secret, model);
  try { await check(base); }
  finally {
    const closed = once(server,"close");
    server.close();
    server.closeAllConnections();
    await closed;
  }
}
function post(url: string, value: unknown, extra: Record<string,string> = {}) {
  return fetch(url, {method:"POST", signal:AbortSignal.timeout(5000),
    headers:{"Content-Type":"application/json","X-Desk":"practice",...extra},
    body:JSON.stringify(value)});
}
async function poll(url: string) {
  for (let i=0;i<50;i++) {
    const result = await (await fetch(url, {signal:AbortSignal.timeout(1500)})).json() as
      {state:string;route?:string};
    if (["done","failed"].includes(result.state)) return result;
    await wait(50);
  }
  throw Error("exceeded wait");
}

test("validate and normalize", () => {
  for (const x of [null, [input], 6, {}, {...input,admin:true}, {...input,text:" "},
                   {...input,id:"x?"}, {...input,text:"x".repeat(301)}]) assert.equal(parse(x),null);
  assert.deepEqual(parse({...input,text:" "+input.text}),input);
});
test("classify locally", () => {
  assert.equal(nearest(input.text),"billing");
  assert.equal(nearest("cracked screen repair"),"repair");
  assert.equal(nearest("parcel tracking delivery"),"shipping");
  assert.equal(nearest("purple umbrella"),"review");
  assert.equal(nearest("duplicate charge payment invoice parcel tracking delivery delay"),"review");
});
test("web page, two simultaneous submissions, conflict and final status", async () => {
  await useDesk(async base => {
    assert.match(await (await fetch(base)).text(),/Ticket message/);
    for (const part of ["/client.js","/desk.css"]) assert.equal((await fetch(base+part)).status,200);
    const results = await Promise.all([post(base+"/jobs", input),post(base+"/jobs", input)]);
    assert.deepEqual(results.map(r=>r.status).sort(),[200,202]);
    const jobs = await Promise.all(results.map(r => r.json())) as Array<{id:string;state:string}>;
    assert.equal(jobs[0].id,jobs[1].id);
    assert.equal(jobs[results.findIndex(r => r.status === 202)].state,"queued");
    assert.equal((await post(base+"/jobs", {...input,text:"other"})).status,409);
    const final = await poll(base+"/jobs/"+jobs[0].id);
    assert.equal(final.route,"billing");
    assert.equal(final.state,"done");
  });
});
test("reject invalid bodies and outside origins", async () => {
  await useDesk(async base => {
    const url = base+"/jobs";
    assert.equal((await post(url, {text:4})).status,400);
    assert.equal((await post(url, input, {"Content-Type":"text/plain"})).status,415);
    assert.equal((await post(url, input, {Origin:"https://example.invalid"})).status,403);
    assert.equal((await post(url, {text:"q".repeat(5000)})).status,413);
    assert.equal((await fetch(url+"/missing")).status,404);
  });
});
test("signed sender and freshness", async () => {
  await useDesk(async base => {
    const url = base+"/events";
    const headers = (ts: string) => ({"X-Time":ts,
      "X-Signature":signature(secret,ts,Buffer.from(JSON.stringify(input)))});
    const now = Math.floor(Date.now()/1000);
    assert.equal((await post(url,input)).status,403);
    assert.equal((await post(url,input,headers(String(now-500)))).status,403);
    assert.equal((await post(url,{...input,text:"changed"},headers(String(now)))).status,403);
    const res = await post(url,input,headers(String(now)));
    assert.equal(res.status,202);
    const job = await res.json() as {id:string};
    assert.equal((await post(url,input,headers(String(now)))).status,200);
    assert.equal((await poll(base+"/jobs/"+job.id)).route,"billing");
  });
});
test("out-of-contract prediction becomes failed", async () => {
  await useDesk(async base => {
    const result = await post(base+"/jobs",input);
    const job = await result.json() as {id:string};
    const final = await poll(base+"/jobs/"+job.id);
    assert.equal(final.state,"failed");
    assert.equal(final.route,undefined);
  }, () => "unexpected");
});
