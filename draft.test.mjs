import {test} from "node:test";
import assert from "node:assert/strict";
import {draft} from "./demo/draft.mjs";
const data = {company:"Company",role:"Developer",brief:"SQL, Python and C++",sender:"Team",projects:"App | React\nAnalysis | Python, SQL\nTool | C++"};
test("ranks projects by overlap and respects punctuation",()=>{
  const out=draft(data);
  assert.deepEqual(out.matches,["python","sql","c++"]);
  assert.doesNotMatch(out.message,/App/);
  assert.ok(out.message.indexOf("Analysis") < out.message.indexOf("Tool"));
});
test("omits unsupported claims and rejects bad links",()=>{
  assert.equal(draft({...data,projects:"App | Rust"}).matches.length,0);
  assert.throws(()=>draft({...data,projects:"Bad | Python | invalid"}),/HTTPS/);
  assert.throws(()=>draft({...data,role:" "}),/Enter/);
});
