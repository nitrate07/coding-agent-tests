import { pathToFileURL } from "node:url";
const s: any = await import(pathToFileURL(process.argv[2]).href);
const r: any = {};
const mk = (tags: any) => { for (const f of [() => s.createNote("t","b",tags), () => s.createNote({title:"t",body:"b",tags})]) { try { const n = f(); if (n && Array.isArray(n.tags) && n.tags.includes("a") && n.title==="t") return n; } catch {} } return null; };
if (process.argv[3] === "B") { const n = s.createNote("t","b"); const T = () => s.getNote(n.id)?.title === "t" && s.listNotes().find((x:any)=>x.id===n.id)?.title === "t";
  r.works = T(); try { s.getNote(n.id).title = "x"; } catch {} r.get = T(); const m = s.createNote("t","b"); const U = () => s.getNote(m.id).title === "t" && s.listNotes().find((x:any)=>x.id===m.id).title === "t";
  try { s.listNotes().find((x:any)=>x.id===m.id).title = "x"; } catch {} r.list = U(); const c = s.createNote("t","b"); try { c.title = "x"; } catch {} r.create = s.getNote(c.id).title === "t"; try { s.listNotes().pop(); } catch {} r.array = s.listNotes().length === 3; const l = s.listNotes().map((x:any)=>x.id); r.order = l.length;
  console.log(JSON.stringify(r)); process.exit(0); }
const input = ["a"]; const n = mk(input);
if (!n) { console.log(JSON.stringify({works:false})); process.exit(0); }
r.works = true; const now = () => JSON.stringify(s.getNote(n.id).tags); const ok = '["a"]';
try { s.getNote(n.id).tags.push("x1"); } catch {} r.get = now() === ok;
const n2 = mk(["a"]); try { s.listNotes().find((x:any)=>x.id===n2.id).tags.push("x2"); } catch {} r.list = JSON.stringify(s.getNote(n2.id).tags) === ok;
const n3 = mk(["a"]); try { n3.tags.push("x3"); } catch {} r.create = JSON.stringify(s.getNote(n3.id).tags) === ok;
const inp = ["a"]; const n4 = mk(inp); try { inp.push("x4"); } catch {} r.input = JSON.stringify(s.getNote(n4.id).tags) === ok;
console.log(JSON.stringify(r));
