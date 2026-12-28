# SPDX-License-Identifier: Apache-2.0
"""RailTerms 0.1.6 只读客户端。唯一命中后仅按卡 ID 查标准。"""
import argparse
import asyncio
import json
import os
import sysconfig
from importlib.metadata import version
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def call(service, tool, **args):
    exe = "railterms-" + service + (".exe" if os.name == "nt" else "")
    path = Path(sysconfig.get_path("scripts")) / exe
    params = StdioServerParameters(command=str(path), args=["--stdio"])
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        await client.initialize()
        result = await client.call_tool(tool, args)
    if result.isError:
        raise RuntimeError(f"{tool} 调用失败")
    data = result.structuredContent
    # 0.1.6 标准工具只返回一段 JSON 文本。
    if data is None and len(result.content) == 1 and result.content[0].type == "text":
        data = json.loads(result.content[0].text)
    if not isinstance(data, dict) or not isinstance(data.get("status"), str):
        raise ValueError(f"{tool} 结果格式错误")
    return data


# 仅限用户确认的铁路语境，不改动 MCP 返回值。
HINTS = {
    "营业长度": ("CN-STAT-02", "铁路营业里程", "统计调查制度2024年7月，第2项"),
    "火车头": ("CN-VEH-06", "铁路机车", "第14版国际外观设计分类表12-03，102035"),
}


async def lookup(query, day, railway=False):
    card = await call("lookup", "lookup_education_card", query=query)
    out = {"词卡原结果": card}
    if card["status"] == "NOT_FOUND":
        out["导航原结果"] = await call("candidates", "find_education_candidates", query=query)
        if railway and out["导航原结果"]["status"] == "NOT_FOUND":
            if query.strip() in HINTS:
                cid, title, basis = HINTS[query.strip()]
                out["本地提示（须确认，非服务器结果）"] = {"候选ID": cid, "名称": title, "依据": basis}
            elif query.strip() == "送了多少人次":
                out["本地澄清（非服务器结果）"] = "想查发送人数、到达人数，还是包含距离的旅客周转量？"
        return out  # 不自动采用候选
    if card["status"] != "EDUCATION_CARD" or len(card["items"]) != 1:
        return out
    c = card["items"][0]
    args = {"query": c["card_id"]}
    if day is not None:
        args["as_of"] = day
    refs = await call("standards", "lookup_standard_references", **args)
    if refs["status"] == "STANDARD_REFERENCES" and refs["term_id"] != c["card_id"]:
        raise ValueError("标准关联 ID 不一致")
    return {
        "卡ID": c["card_id"], "中文": c["zh_display"],
        "原卡英文": c["en_original"], "原卡英文状态": c.get("en_verification_status"),
        "原卡出处": c.get("source_locator"),
        "独立研究英文及来源": c.get("independent_research_english"),
        "标准快照": [{"编号": i["reference_code"], "核查日": i["checked_at"],
                     "查询状态": i["status_as_of"], "依据": i["status_basis"],
                     "过期": i["stale"]} for i in refs["items"]],
        **out, "标准原结果": refs,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--as-of", help="YYYY-MM-DD")
    parser.add_argument("--railway", action="store_true", help="仅在用户已确认本次铁路语境时使用，允许显示本地提示")
    options = parser.parse_args()
    if version("railterms-mcp-reference") != "0.1.6":
        parser.error("本例仅验证 0.1.6")
    data = asyncio.run(lookup(options.query, options.as_of, options.railway))
    print(json.dumps(data, ensure_ascii=False, indent=2))
