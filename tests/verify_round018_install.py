"""Installed actual SDK targeted checks for verified new associations and English evidence."""
import asyncio,json,os,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
B=Path(sys.executable).parent
STAT_CODE="国铁综〔2024〕16号";STAT_IDS=["CN-STAT-02","CN-STAT-03","CN-STAT-04","CN-STAT-07","CN-STAT-08"]
NEW_LINKS=[("CN-INFO-03","交通运输部令2018年第8号"),("CN-INFO-03","交通运输部令2026年第18号"),("CN-PAX-02","交通运输部令2022年第37号"),("10.12677/design.2023.82058#term-guidance-system","交通运输部令2022年第37号"),("CN-SVC3-04","交运规〔2025〕3号"),("CN-GPUB-02","中华人民共和国主席令第6号（2023）"),("CN-STAT-06",STAT_CODE),("CN-STAT-05",STAT_CODE),("CN-CORE-14",STAT_CODE),("10.3390/su18126037#term-average-transport-distance",STAT_CODE)]
BILINGUAL="regional (suburban) railway";NEWS_CODE="国家铁路局2026-12-17统计发布稿"
async def call(command,tool,qs):
    p=StdioServerParameters(command=str(B/command),args=["--stdio"],cwd=os.getcwd(),env={"PYTHONDONTWRITEBYTECODE":"1"})
    async with stdio_client(p) as (r,w),ClientSession(r,w) as sess:
        init=await sess.initialize();answers=[]
        for q in qs:
            hit=await sess.call_tool(tool,q);assert not hit.isError
            d=hit.structuredContent or json.loads(hit.content[0].text);answers.append(d.get("result",d))
        print(command,len(answers),init.protocolVersion,flush=True);return answers
async def main():
    cases=[{"query":cid} for cid,_ in NEW_LINKS]+[{"query":cid} for cid in STAT_IDS]+[{"query":"CN-INFO-03","as_of":date} for date in ("2026-12-28","2027-02-28","2027-03-01")]+[{"query":"CN-CORE-14"},{"query":BILINGUAL},{"query":"CN-STAT2-03"}]
    r=await call("railterms-standards","lookup_standard_references",cases)
    for (cid,code),a in zip(NEW_LINKS,r):
        assert a["term_id"]==cid and sum(x["reference_code"]==code for x in a["items"])==1
        if cid in ("CN-CORE-14","10.3390/su18126037#term-average-transport-distance") and code==STAT_CODE:
            x=next(x for x in a["items"] if x["reference_code"]==code);assert x["relation"]=="TOPIC_RELATED" and x["locator"] is None and "同义" in x["notes"]
    for cid,a in zip(STAT_IDS,r[10:15]):
        x=next(x for x in a["items"] if x["reference_code"]==STAT_CODE);assert "国统制〔2024〕131号" in x["notes"] and any(".pdf#page=" in u for u in x["source_urls"]) and x["effective"] is None
    for a,expect in zip(r[15:18],[("CURRENT","NOT_YET_EFFECTIVE"),("UNKNOWN","UNKNOWN"),("UNKNOWN","UNKNOWN")]):
        x={x["reference_code"]:x for x in a["items"]};old=x["交通运输部令2018年第8号"];new=x["交通运输部令2026年第18号"]
        assert (old["status_as_of"],new["status_as_of"])==expect and old["repealed"] is None
    news=next(x for x in r[18]["items"] if x["reference_code"]==NEWS_CODE)
    assert news["rights_basis"]=="PUBLIC_METADATA_REFERENCE_ONLY" and news["status_at_check"]=="UNKNOWN" and "不主张新闻正文再分发授权" in news["notes"]
    assert r[19]["status"]=="NOT_FOUND"
    assert any(x["reference_code"]==STAT_CODE and x["relation"]=="EXACT_WORD_FORM" and "第14项" in x["locator"] for x in r[20]["items"])
    e=await call("railterms-lookup","lookup_education_card",[{"query":BILINGUAL},{"query":"市域（郊）铁路"},{"query":"regional suburban railway"}])
    c=e[0]["items"][0];assert c["card_id"]=="CN-LINE2-03" and c["en_original"]=="" and e[1]["items"]==[c] and e[2]["status"]=="NOT_FOUND"
    assert c["independent_research_english"]["source"]["doi"]=="10.12677/mos.2025.147529"
    n=await call("railterms-candidates","find_education_candidates",[{"query":"railway terminology: "+BILINGUAL}])
    assert n[0]["items"][0]["card_id"]=="CN-LINE2-03" and n[0]["items"][0]["independent_research_english"]==c["independent_research_english"]
    stats=await call("railterms-lookup","lookup_education_card",[{"query":"CN-STAT4-03"},{"query":"CN-STAT4-04"}])
    expected=["反映一定时期内高铁快运所发送物品重量的统计指标。","反映高铁快运所承运物品重量及相应运输距离的运输工作量指标。"]
    for answer,explanation in zip(stats,expected):
        card=answer["items"][0]
        assert card["explanation"]==explanation and "重量" in card["explanation"] and "数量" not in card["explanation"]
    for a in r:
        for row in a["items"]:
            if row["reference_code"]==STAT_CODE:
                note=row["notes"]
                if row["term_id"]=="CN-STAT2-03":
                    assert "2024-08-28" in note and "2024-08-20" in note and "国统制〔2024〕131号" in note
                    continue
                assert "2024-08-28公开" in note and "2024-08-20签发" in note and "2024-08-29" not in note
                assert "有效期至2027年7月" in note and "国统制〔2024〕131号" in note
    extra=await call("railterms-lookup","lookup_education_card",[{"query":"CN-STAT4-01"},{"query":"CN-STAT4-02"},{"query":"CN-STAT4-05"}])
    for answer in stats+extra:
        note=answer["items"][0]["attribution_and_changes"]
        assert "2024-08-28公开" in note and "成文2024-08-20" in note and "2024-08-29" not in note
    print("round018 targeted actual SDK calls: 30; all passed",flush=True)
if __name__=="__main__":asyncio.run(main())
