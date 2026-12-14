import express, { type ErrorRequestHandler } from "express";
import { createHash, createHmac, randomBytes, randomUUID, timingSafeEqual } from "node:crypto";
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { once } from "node:events";
import { setTimeout as wait } from "node:timers/promises";

const host = "127.0.0.1";
const labels = ["repair", "shipping", "billing", "review"];
const table = readFileSync(new URL("../projects/inbox/training.csv", import.meta.url), "utf8");

// The bundled data is a fixed, two-column, letters-only fixture.
function words(message: string) {
  return new Set(message.toLowerCase().match(/[a-z]+/g) ?? []);
}
const examples = table.trim().split(/\r?\n/).slice(1).map(line => {
  if (!/^(repair|shipping|billing),[a-z ]+$/.test(line)) throw Error("bad training data");
  const [label, text] = line.split(",");
  return { label, tokens: words(text) };
});

export function nearest(text: string) {
  const query = words(text);
  let best = 0;
  const winners = new Set<string>();
  for (const {label, tokens} of examples) {
    const hits = [...query].filter(word => tokens.has(word)).length;
    const score = hits / new Set([...query, ...tokens]).size;
    if (score > best) {
      best = score;
      winners.clear();
    }
    if (score === best) winners.add(label);
  }
  return best >= 0.5 && winners.size === 1 ? [...winners][0] : "review";
}

// book-start check
type Submission = { id: string; text: string };

export function parse(value: unknown): Submission | null {
  if (!value || typeof value !== "object") return null;
  if (!("id" in value && "text" in value)) return null;
  if (Object.keys(value).length !== 2) return null;
  const { id, text } = value;
  if (typeof id !== "string" || typeof text !== "string") {
    return null;
  }
  if (!/^[a-zA-Z0-9-]{1,48}$/.test(id)) return null;
  if (!text.trim() || text.length > 300) return null;
  return { id, text: text.trim() };
}
// book-end check

type Job = {
  id: string;
  state: "queued" | "running" | "done" | "failed";
  route?: string;
};
type Classifier = (text: string) => Promise<string>;

// book-start fetch
export async function predict(url: string, text: string) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
    redirect: "error",
    signal: AbortSignal.timeout(2500),
  });
  if (!response.ok) throw Error("model unavailable");
  const result: unknown = await response.json();
  if (result && typeof result === "object" && "route" in result
      && typeof result.route === "string"
      && labels.includes(result.route)) {
    return result.route;
  }
  throw Error("unexpected prediction");
}
// book-end fetch

// book-start work
async function work(job: Job, text: string, classify: Classifier) {
  job.state = "running";
  try {
    job.route = await classify(text);
    job.state = "done";
  } catch {
    job.state = "failed";
  }
}
// book-end work

export function signature(secret: string, time: string, bytes: Buffer) {
  return createHmac("sha256", secret).update(time + ".").update(bytes).digest("hex");
}

export async function start(port = 0, secret = randomBytes(32).toString("hex"),
                            model: (text: string) => string = nearest) {
  if (!Number.isInteger(port) || port < 0 || port > 65535) throw Error("invalid port");
  if (secret.length < 32) throw Error("use a fresh secret of at least 32 characters");
  const app = express();
  app.disable("x-powered-by");
  let base = "";
  const jobs = new Map<string, Job>();
  const seen = new Map<string, {digest: string; job: Job}>();
  app.use((req, res, next) => {
    if (!base || "http://" + req.headers.host !== base ||
        (req.headers.origin && req.headers.origin !== base)) {
      return res.sendStatus(403);
    }
    res.set("Cache-Control", "no-store");
    res.set("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'");
    res.set("X-Content-Type-Options", "nosniff");
    next();
  });
  for (const file of ["index.html", "client.js", "desk.css"]) {
    app.get(file === "index.html" ? "/" : "/" + file, (_, res) => {
      res.sendFile(file, { root: import.meta.dirname });
    });
  }
  app.post("/model", express.json({limit:"4kb", inflate:false}), async (req, res) => {
    const text: unknown = req.body?.text;
    if (typeof text !== "string" || !text.trim() || text.length > 300) return res.sendStatus(400);
    await wait(350); // Make the in-progress state visible for practice.
    res.json({ route: model(text) });
  });
  const body = express.raw({type:"application/json", limit:"4kb", inflate:false});
  app.post(["/jobs", "/events"], body, (req, res) => {
    const bytes: unknown = req.body;
    if (!Buffer.isBuffer(bytes)) return res.sendStatus(415);
    if (req.path === "/events") {
      const time = req.get("X-Time") ?? "";
      const sent = req.get("X-Signature") ?? "";
      if (!/^\d{10}$/.test(time) || Math.abs(Date.now()/1000 - Number(time)) > 90
          || !/^[0-9a-f]{64}$/.test(sent)) return res.sendStatus(403);
      const expected = signature(secret, time, bytes);
      if (!timingSafeEqual(Buffer.from(sent), Buffer.from(expected))) return res.sendStatus(403);
    } else if (req.get("X-Desk") !== "practice") return res.sendStatus(403);
    let item;
    try {
      item = parse(JSON.parse(new TextDecoder("utf-8", {fatal:true}).decode(bytes)));
    } catch { return res.sendStatus(400); }
    if (!item) return res.sendStatus(400);
    const key = req.path + "/" + item.id;
    const digest = createHash("sha256").update(item.text).digest("hex");
    const prior = seen.get(key);
    if (prior) {
      if (prior.digest !== digest) return res.sendStatus(409);
      return res.json(prior.job);
    }
    if (jobs.size >= 100) return res.sendStatus(503);
    const job: Job = { id: randomUUID(), state:"queued" };
    seen.set(key, {digest, job});
    jobs.set(job.id, job);
    res.status(202).json(job);
    setImmediate(() => { void work(job, item.text, text => predict(base + "/model", text)); });
  });
  app.get("/jobs/:id", (req, res) => {
    const job = jobs.get(req.params.id);
    if (!job) return res.sendStatus(404);
    res.json(job);
  });
  const fail: ErrorRequestHandler = (err, _req, res, _next) => {
    res.sendStatus([400,413,415].includes(err?.status) ? err.status : 500);
  };
  app.use(fail);
  const server = createServer({ requestTimeout: 5000, headersTimeout: 5000 }, app);
  server.listen(port, host);
  await once(server, "listening");
  const address = server.address();
  if (!address || typeof address === "string") throw Error("no port");
  base = "http://" + host + ":" + address.port;
  return { server, base };
}
