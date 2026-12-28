"""Real SDK regression for the independent review's three concrete issues."""
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

B=Path(sys.executable).parent
async def call(command,tool,qs):
    p=StdioServerParameters(command=str(B/command),args=["--stdio"],cwd=os.getcwd(),env={"PYTHONDONTWRITEBYTECODE":"1"})
    async with stdio_client(p) as (r,w),ClientSession(r,w) as sess:
        init=await sess.initialize()
        answers=[]
        for q in qs:
            hit=await sess.call_tool(tool,q)
            if hit.isError: answers.append({"status":"TOOL_ARGUMENT_ERROR"});continue
            d=hit.structuredContent or json.loads(hit.content[0].text);answers.append(d.get("result",d))
        print(command,len(answers),init.protocolVersion,flush=True);return answers

async def main():
    neg=["third rail","guard rail","light rail","conductor rail","commuter passenger","rail replacement bus"]
    pos=[("rail","Q633423"),("what is rail","Q633423"),("what does rail mean","Q633423"),("explain passenger","Q319604"),("commuter rail","Q1412403"),("high-speed rail","Q211382")]
    r=await call("railterms-candidates","find_education_candidates",[{"query":"railway terminology: "+q} for q in neg+[q for q,_ in pos]])
    assert all(x["status"]=="CLARIFY" and not x["items"] for x in r[:len(neg)])
    assert [[i["card_id"] for i in x["items"]] for x in r[len(neg):]]==[[cid] for _,cid in pos]
    pairs=[("城市轨道交通传输系统","CN-INFO-02"),("铁路车站广播系统","CN-INFO-04"),("城市轨道交通动车","CN-VEH-03"),("动车组拖车","CN-VEH-04"),("cn-core-01","CN-CORE-01")]
    r=await call("railterms-standards","lookup_standard_references",[{"query":q} for pair in pairs for q in pair]+[{"query":"Ballastless Track"},{"query":"main line"},{"query":"轨枕\n"}])
    for i,(_,cid) in enumerate(pairs):
        a,b=r[2*i:2*i+2];assert a["status"]==b["status"]=="STANDARD_REFERENCES" and a["term_id"]==b["term_id"]==cid and a["items"]==b["items"]
    assert [x["status"] for x in r[-3:]]==["NOT_FOUND","NOT_FOUND","INVALID_QUERY"]
    r=await call("railterms-lookup","lookup_education_card",[{"query":"轨枕\n"},{"query":"轨枕\u200b"},{"query":"x"*1001},{"query":None},{"query":" cn-core-01 "},{"query":"Ballastless Track"}])
    assert [x["status"] for x in r[:3]]==["INVALID_QUERY"]*3
    # Typed MCP schema rejects null before handler, or handler rejects it.
    assert r[3]["status"] in ("INVALID_QUERY","TOOL_ARGUMENT_ERROR")
    assert r[4]["items"][0]["card_id"]=="CN-CORE-01"
    assert r[5]["items"][0]["card_id"]=="CN-CORE-04" and not r[5]["items"][0]["en_original"]
    for cmd,q in (("railterms-standards",["--look","轨枕"]),("railterms-lookup",["--lookup","轨枕\n"])):
        p=subprocess.run([str(B/cmd),*q],capture_output=True,text=True)
        assert p.returncode==2
        if cmd=="railterms-lookup":assert json.loads(p.stdout)["status"]=="INVALID_QUERY"
    print("independent-review boundary SDK calls: 31; CLI checks: 2; all passed",flush=True)

if __name__=="__main__":asyncio.run(main())
