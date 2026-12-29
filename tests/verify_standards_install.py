"""Independent actual MCP SDK acceptance from a non-source directory."""
import asyncio
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import railterms_education
from railterms_education.standards import _load_index, DATA_SHA256
from railterms_education.manifest import FILES, verify

pkg=Path(railterms_education.__file__).resolve().parent
assert pkg.is_relative_to(Path(sys.prefix).resolve())
assert md.version("railterms-mcp-reference")=="0.1.17"
assert hashlib.sha256((pkg/"standard_references.json").read_bytes()).hexdigest()==DATA_SHA256
verify(pkg/"payload")
assert len(FILES)==50
index=_load_index()
assert len(index.by_id)==497 and len(index.records)==234 and sum(map(len,index.records.values()))==342
bindir=Path(sys.executable).parent

def decode(res):
    assert not res.isError
    data=res.structuredContent or json.loads(res.content[0].text)
    return data.get("result",data)

async def calls(command,tool,queries):
    params=StdioServerParameters(command=str(bindir/command),args=["--stdio"],cwd=os.getcwd(),env={"PYTHONDONTWRITEBYTECODE":"1"})
    async with stdio_client(params) as (r,w),ClientSession(r,w) as client:
        init=await client.initialize()
        ts=(await client.list_tools()).tools
        assert [x.name for x in ts]==[tool] and ts[0].annotations.readOnlyHint
        assert not (await client.list_resources()).resources and not (await client.list_prompts()).prompts
        data=[decode(await client.call_tool(tool,q)) for q in queries]
        print(command,len(data),init.protocolVersion,flush=True);return data

async def main():
    q=[
      {"query":"轨枕"},{"query":"CN-CORE-01"},{"query":"CN-CORE-04"},
      {"query":"CN-CORE-13","as_of":"2026-01-01"},
      {"query":"CN-CORE-13","as_of":"2027-01-01"},
      {"query":"CN-INFO-05"},{"query":"CN-INFO-05","as_of":"2026-11-01"},
      {"query":"CN-INFO-05","as_of":"2027-03-01"},
      {"query":"月台"},{"query":"无此铁路专名ABC"},{"query":""},{"query":"轨枕","as_of":"2027-02-30"},
      {"query":"sleepers"},{"query":"CN-STAT-01"},{"query":"CN-INFO-06"},
    ]
    extra=[{"query":cid} for cid in sorted(index.records)]
    r=await calls("railterms-standards","lookup_standard_references",q+extra)
    for query,answer in zip(extra,r[len(q):]):
        assert answer==index.lookup(query["query"]) and answer["status"]=="STANDARD_REFERENCES"
    assert sum(len(x["items"]) for x in r[len(q):])==342
    assert r[0]["items"]==r[1]["items"] and r[0]["status"]=="STANDARD_REFERENCES"
    assert all(x["status_basis"]=="SNAPSHOT_ONLY" for x in r[0]["items"])
    assert any(x["amendments"] and x["status_as_of"]=="PARTIALLY_REVISED" for x in r[2]["items"])
    assert {x["reference_code"]:x["status_as_of"] for x in r[3]["items"]}["GB/T 3314-2006"]=="REPEALED"
    assert all(x["stale"] and x["status_as_of"]=="UNKNOWN" for x in r[4]["items"])
    assert {x["reference_code"]:x["status_as_of"] for x in r[5]["items"]}["交通运输部令2026年第18号"]=="NOT_YET_EFFECTIVE"
    assert {x["reference_code"]:x["status_as_of"] for x in r[6]["items"]}["交通运输部令2026年第18号"]=="NOT_YET_EFFECTIVE"
    assert all(x["stale"] and x["status_as_of"]=="UNKNOWN" for x in r[7]["items"])
    assert [x["status"] for x in r[8:13]]==["NO_REFERENCES","NOT_FOUND","INVALID_QUERY","INVALID_QUERY","NOT_FOUND"]
    assert all(x["status_as_of"]=="UNKNOWN" for x in r[13]["items"])
    assert r[14]["status"]=="STANDARD_REFERENCES"
    future=await calls("railterms-standards","lookup_standard_references", [{"query":cid,"as_of":"2031-01-01"} for cid in sorted(index.records)])
    assert sum(len(x["items"]) for x in future)==342
    assert all(y["status_as_of"]=="UNKNOWN" and y["stale"] for x in future for y in x["items"])
    cards=runpy.run_path(str(pkg/"payload"/"card_demo.py"))["load_cards"]()
    original={c["card_id"]:c for c in cards}
    exact=await calls("railterms-lookup","lookup_education_card",[{"query":"CN-CORE-01"},{"query":"CN-INFO-05"},{"query":"CN-VEH-01"},{"query":"CN-LOG-05"},{"query":"sleepers"}])
    assert [x["items"][0]["card_id"] for x in exact]==["CN-CORE-01","CN-INFO-05","CN-VEH-01","CN-LOG-05","CN-CORE-01"]
    assert all(x["items"][0]==original[x["items"][0]["card_id"]] for x in exact)
    nav=await calls("railterms-candidates","find_education_candidates",[{"query":"铁路术语：轨枕","rail_context":True},{"query":"铁路术语：站厅","rail_context":True},{"query":"铁路术语：电力机车","rail_context":True},{"query":"医学拱顶","rail_context":True}])
    assert [x["items"][0]["card_id"] for x in nav[:3]]==["CN-CORE-01","CN-INFO-05","CN-VEH-01"] and not nav[-1]["items"]
    for delete in (False,True):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);shutil.copytree(pkg,d/pkg.name);p=d/pkg.name/"standard_references.json"
            if delete:p.unlink()
            else:p.write_bytes(p.read_bytes()+b"\n")
            script="from railterms_education.standards import main; main()"
            proc=subprocess.run([sys.executable,"-c",script,"--lookup","轨枕"],cwd=d,env={**os.environ,"PYTHONPATH":t},capture_output=True,text=True)
            assert proc.returncode==2 and not proc.stdout and "rejected" in proc.stderr
    print(json.dumps({"standard_sdk_queries":len(r)+len(future),"legacy_exact_sdk_queries":len(exact),"legacy_candidate_sdk_queries":len(nav),"tamper_rejections":2,"association_rows":342,"associated_cards":len(index.records),"unique_cards":497,"SDK":md.version("mcp"),"python":sys.version.split()[0]},ensure_ascii=False))

if __name__=="__main__":asyncio.run(main())
