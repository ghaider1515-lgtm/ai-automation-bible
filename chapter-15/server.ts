import { start } from "./desk.ts";

const value = process.env.PORT ?? "0";
if (!/^\d{1,5}$/.test(value)) throw Error("PORT must be decimal");
const { base } = await start(Number(value), process.env.DESK_WEBHOOK_SECRET || undefined);
console.log("Practice desk · open", base, "· Ctrl+C stops this session");
