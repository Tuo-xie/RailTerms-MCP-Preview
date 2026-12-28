"""Installed real SDK, independent historical 81-case matrix and new research evidence."""
import asyncio
import json
import os
from pathlib import Path
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

B=Path(sys.executable).parent
# Same explicit reviewed historical fixtures, not derived from current status implementation.
FREIGHT_IDS=["CN-F-01",*(f"CN-F-{i:02}" for i in range(3,14))]
FREIGHT_STATUS=[
 ("2026-02-02","UNKNOWN","HISTORICAL_INTERVAL_NOT_VERIFIED",False),
 ("2026-02-03","NOT_YET_EFFECTIVE","DATED_FUTURE_EFFECT",False),
 ("2026-02-25","NOT_YET_EFFECTIVE","DATED_FUTURE_EFFECT",False),
 ("2026-04-30","NOT_YET_EFFECTIVE","DATED_FUTURE_EFFECT",False),
 ("2026-05-01","UNKNOWN","HISTORICAL_INTERVAL_NOT_VERIFIED",False),
 ("2026-12-28","CURRENT","CHECK_DATE_SNAPSHOT",False)]
OLD_RULE_STATUS=[
 ("2026-12-28","CURRENT","CHECK_DATE_SNAPSHOT",False),
 ("2027-02-28","UNKNOWN","AFTER_CHECK_DATE",True),
 ("2027-03-01","UNKNOWN","AFTER_CHECK_DATE",True)]
OLD_IDS=["CN-INFO-05", "CN-INFO-06", "CN-INFO-10"]


async def call(command,tool,qs):
    p=StdioServerParameters(command=str(B/command),args=["--stdio"],cwd=os.getcwd(),env={"PYTHONDONTWRITEBYTECODE":"1"})
    async with stdio_client(p) as (r,w),ClientSession(r,w) as sess:
        init=await sess.initialize()
        answers=[]
        for q in qs:
            hit=await sess.call_tool(tool,q);assert not hit.isError
            d=hit.structuredContent or json.loads(hit.content[0].text);answers.append(d.get("result",d))
        print(command,len(answers),init.protocolVersion,flush=True);return answers

async def main():
    cases=[(cid,code,day,status,basis,stale) for ids,code,rows in [(FREIGHT_IDS,"交通运输部令2026年第2号",FREIGHT_STATUS),(OLD_IDS,"交通运输部令2018年第8号",OLD_RULE_STATUS)]
           for cid in ids for day,status,basis,stale in rows]
    assert len(cases)==81
    r=await call("railterms-standards","lookup_standard_references",[{"query":cid,"as_of":day} for cid,_,day,*_ in cases]+[{"query":"ballast-bed"}])
    for (cid,code,day,status,basis,stale),answer in zip(cases,r):
        assert answer["term_id"]==cid
        row=next(x for x in answer["items"] if x["reference_code"]==code)
        assert (row["status_as_of"],row["status_basis"],row["stale"])==(status,basis,stale),(cid,day,code,row)
    assert r[-1]["status"]=="NOT_FOUND"
    exact=await call("railterms-lookup","lookup_education_card",[{"query":"ballast-bed"},{"query":"ballast bed"},{"query":"道床"},{"query":"Economic Connection Strength"},{"query":"铁路装车数"}])
    c=exact[0]["items"][0];assert c["card_id"]=="CN-CORE-06" and c["en_original"]=="" and c["independent_research_english"]["source"]["doi"]=="10.12677/ojtt.2023.126058"
    assert exact[2]["items"]==[c] and exact[1]["status"]==exact[4]["status"]=="NOT_FOUND"
    assert exact[3]["items"][0]["card_id"]=="CN-ECON-01"
    cand=await call("railterms-candidates","find_education_candidates",[{"query":"railway terminology: ballast-bed"},{"query":"railway terminology: Economic Connection Strength"}])
    assert cand[0]["items"][0]["card_id"]=="CN-CORE-06" and cand[0]["items"][0]["independent_research_english"]==c["independent_research_english"]
    assert cand[1]["items"][0]["card_id"]=="CN-ECON-01"
    print("round017 actual history: 81; supplemental query checks: 8; all passed",flush=True)
if __name__=="__main__":asyncio.run(main())
