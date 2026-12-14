# Browser ticket desk

Intermediate, 45 minutes. Use a laptop with Node.js 24.24.0, npm 11 and a current browser. Keep the entire extracted companion tree. Run in chapter-15. A package registry or a full local npm cache is needed for the first install. The app then stays local. The pinned dependencies include Express 5 and TypeScript 7. No trained model download, API key, GPU or service bill.

```sh
# book-start install
node --version
npm --version
npm ci --ignore-scripts --no-audit --no-fund
npm run check
npm test
npm start
# book-end install
```

Use a fresh extracted copy because npm ci replaces the installed dependency directory. Open the exact 127.0.0.1 address printed by the server. Follow Figures 15.1–15.3. The form posts a synthetic ticket and polls a status URL. The job calls a second route with fetch. A nearest-neighbor classifier compares the message with the twelve local examples in ../projects/inbox/training.csv. No third-party service receives it. Try duplicate payment invoice for billing and purple umbrella for review.

Use only on a trusted single-user machine. PORT defaults to zero, letting the system choose. DESK_WEBHOOK_SECRET is optional and must be at least 32 characters if set. Prefer a high-entropy generated value. No dotenv loader. Keys stay on the server. The signed event demonstration is fully exercised by npm test with a fresh random secret. Do not put a shared secret in browser JavaScript. The browser header is only a practice guard. Local processes can still submit requests.

Run npm test to check simultaneous submissions, wrong origins, invalid bodies, stale and altered signatures, and failures. A 403 in the browser can mean a mismatched origin. Open the printed URL directly. A 409 means a previous request ID was reused for another message. A 503 after 100 unique jobs is the demonstration cap. Starting a new process loses all earlier state. A missing file error often means the chapter was separated from its sibling projects folder.

Deploy only as a local exercise. Press Ctrl+C to stop. Remove the disposable copy after review. For deployment beyond a laptop add real authentication, per-user authorization, canonical input processing, a durable job store, rate limits, a bounded worker queue, redacted telemetry and recovery tests. The default JSON parser keeps the last occurrence of duplicate keys. Use one consistent duplicate-rejecting parser at trust boundaries before production. See solutions.md for the challenge.
