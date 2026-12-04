import assert from "node:assert/strict";
import test from "node:test";
import {mkdtempSync,writeFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {assertFresh,candidateVersions,verifiedVersion} from "./candidate-versions.mjs";

const slug="paper-2", date="July 24, 2026", version="v1.7.131";
const state={slug,currentVersion:version,lastUpdated:date,sitePdfPath:"/papers/test_"+version+".pdf"};
const witness={source:"papers:listAllPaperStates",observedAt:new Date().toISOString(),papers:[state]};
const papers=[{slug,site_pdf_path:state.sitePdfPath}];
const row={paper_slug:slug,version,datestamp:date,created_at:300};
test("publication date precedes insertion order; historical tags need no v prefix",()=>{
  assert.equal(verifiedVersion(slug,papers,[{...row,version:"1.7.130",created_at:500,datestamp:"2026-07-22"},row],witness),version);
  assert.equal(verifiedVersion(slug,papers,[{...row,version:"vOld",created_at:100},row],witness),version);
});
test("fails closed for ambiguity, bad date, missing rows, stale evidence and release drift",()=>{
  for(const [ps,vs,w] of [[papers,[row,row],witness],[papers,[{...row,datestamp:"unknown"}],witness],
    [[],[row],witness],[papers,[],witness],[papers,[row],{...witness,papers:[]}],
    [papers,[{...row,version:"vOld"}],witness],[[{...papers[0],site_pdf_path:"/wrong.pdf"}],[row],witness]])
    assert.throws(()=>verifiedVersion(slug,ps,vs,w));
  for(const age of [-1000,901000]) assert.throws(()=>assertFresh({...witness,observedAt:new Date(Date.now()-age).toISOString()}));
});
test("PostgREST contract requires complete results; resolver never calls Convex",async t=>{
  const dir=mkdtempSync(join(tmpdir(),"versions-"));t.after(()=>rmSync(dir,{recursive:true,force:true}));
  const file=join(dir,"comparison.json");writeFileSync(file,JSON.stringify(witness));
  Object.assign(process.env,{FIGURE_VERSION_COMPARISON:file,SUPABASE_URL:"https://pg.example",SUPABASE_SERVICE_ROLE_KEY:"fixture"});
  let truncated=false;
  t.mock.method(globalThis,"fetch",async (url,options)=>{
    assert.equal(url.origin,"https://pg.example");assert.equal(options.headers.Prefer,"count=exact");
    const list=url.pathname==="/rest/v1/papers"?papers:[row];
    return Response.json(list,{headers:{"Content-Range":truncated?"0-0/2":"0-0/1"}});
  });
  assert.equal((await candidateVersions([slug])).versions[slug],version);
  truncated=true;await assert.rejects(candidateVersions([slug]),/Incomplete/);
});
