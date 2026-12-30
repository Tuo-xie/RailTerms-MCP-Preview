"""Opt-in railway educational literal navigation, separate from the exact card server."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any

BASE_COMMIT = "4be6ce715d96a190aaabe848b3a306d6bd66e613"
DEMO_SHA = "5bbbe91331926648df44c1d6b319b1a062bf6100cfd0575e936170ac0ab3e653"
NOTICE = "仅为公开教育知识卡的字面候选导航；不提供定义、业务判断、设计、操作、检修或现行法规解释。并非语义检索或审定对译。"
SUFFIXES = ("（中文编辑拟称）", "（跨来源中文教学名）", "（中文教学限定）")
MAX_QUERY = 1000
MAX_ITEMS = 8
RELATED_FILE = "RELATED-CHINESE-EVIDENCE.json"
RELATED_SHA = "3b2ead59c817ae5824f1df9aa46e373cf7ef036132439bab853cbffbc8fb667b"
RAIL_QUALITY_SCOPE = re.compile(r"(?:铁路|铁道)\s*(?:(?:领域|行业)\s*)?(?:的\s*)?(?:(?:旅客(?:运输)?|客运|货物(?:运输)?|货运|运输(?:企业)?)\s*)?(?:(?:领域|行业|中)\s*)?(?:的\s*)?(?:[:：]\s*)?$")
# These identify context or potential conflicts, never create search aliases.
DOMAIN = re.compile(r"铁路|铁道|轨道交通|高铁|火车|列车|城轨|地铁|(?<![\w-])(?:railway|railways|railroad|railroads|rail transit|high-speed rail|train|trains|metro)(?![\w-])")
DOMAIN_PREFIX = re.compile(r"^\s*(?:铁路术语|铁路学习|铁路词汇|轨道交通术语|中国铁路术语|英国铁路术语|欧盟铁路术语|eu railway terminology|eu railway terms|european union railway terminology|rail terminology|railway terminology|railway terms|rail transport terminology)\s*[:：]\s*")
EU_CONTEXT = re.compile(r"欧盟|欧洲联盟|(?<![\w-])(?:eu|european union)(?![\w-])")
NEG = re.compile(r"不要查|别查|不用查|无需查|不必查|不查|不问|不想查|(?<!是)不是|不指|不包括|不涉及|并非|而非|排除|除外|非铁路|(?<![\w-])(?:not|never|except|exclude|excluding|unrelated|non-rail|nonrail)(?![\w-])")
OUT = re.compile(r"医疗|医学|肿瘤|病理|癌症|股票|证券|会计软件|电子游戏|电影|编程语言|软件开发|汽车发动机|公路汽车|飞行器|航空器|(?<![\w-])(?:medical|medicine|clinical|cancer|stock market|securities|automotive|car engine|highway|aircraft|video game|software development)(?![\w-])")
OP = re.compile(r"如何(操作|维修|检修|安装|调试|旁路|绕过|破解|短接|设置|控制|设计)|怎么(操作|维修|检修|安装|调试|旁路|绕过|破解|短接|设置|控制|设计)|怎样(操作|维修|检修|安装|调试|旁路|绕过|破解|短接|设置|控制|设计)|操作步骤|维修步骤|检修步骤|施工步骤|故障处置|参数设置|控制逻辑|布置方案|接线方法|参数阈值|(?<![\w-])(?:how to (?:operate|repair|install|configure|bypass|disable|wire|design)|step-by-step|wiring diagram|control logic|operating procedure)(?![\w-])")
# Short Han forms need local word-like boundary evidence, not sentence whitelisting.
LEFT_CUE = re.compile(r"(?:什么是|请问|想知道|想了解|谈到|提到|所谓|了解|解释|关于|查找|整理|学习|比较|对比|指的|指|以及|还有|和|与|及|或|的|是|说|看|为|叫|把|给|用|有|中|里|比如|例如|铁路|铁道|列车|轨道交通|地铁|城轨|高铁)$")
RIGHT_CUE = re.compile(r"^(?:是什么|是什么意思|什么意思|有什么|有何|分别|是指|指什么|指的是|区别|不同|含义|意思|用途|概念|来源|为什么|怎么理解|如何理解|如何区分|能否|能不能|是否|介绍|解释|相关|常见|这个|这一|这种|这一类|的一|的|是|在|和|与|及|或|之间|呢|吗|为|指|被|有|会|能|等|属于|包括)")
HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")
# Single-word broad English labels cannot act as free-floating embedded retrieval signals
# without independent rail context and a local query cue. No new vocabulary aliases.
EN_BROAD = {"rail","passenger","renewal","capex","opex","rab","pidd"}
# A prior English content word can be a noun-phrase modifier. Only explicit
# function words/query cues or punctuation allow broad terms in that position.
EN_LEFT_CUES = frozenset("a an the this that these those what which does do did is are was were be means mean definition of for in on about with to from by as and or vs versus compare comparing define definition explain explaining describe describing identify find found search lookup look up mentioned mention called named word term form read saw show tell me know understand".split())

def norm(s: str) -> str:
    return " ".join(s.strip().casefold().split())

def load_fixed_cards() -> list[dict[str,Any]]:
    demo=Path(__file__).with_name("card_demo.py")
    if hashlib.sha256(demo.read_bytes()).hexdigest()!=DEMO_SHA:
        raise ValueError("固定版 card_demo.py 校验失败；不加载其他版本。")
    import card_demo
    if Path(card_demo.__file__).resolve()!=demo.resolve():
        raise ValueError("card_demo 路径不匹配")
    cards=card_demo.load_cards()
    if len(cards)!=497 or len({c["card_id"] for c in cards})!=497:
        raise ValueError("固定数据卡片数量或编号不一致")
    return cards

def forms(card: dict[str,Any]) -> list[tuple[str,str]]:
    d=card["zh_display"];bare=d
    for s in SUFFIXES: bare=bare.removesuffix(s)
    seen=set();out=[]
    for k,v in (("zh_source_original",card.get("zh_source_original","")),("en_original",card["en_original"]),
                ("en_source_expansion",card.get("en_source_expansion","")),
                ("en_source_abbreviation",card.get("en_source_abbreviation","")),
                ("independent_research_english",card.get("independent_research_english",{}).get("independent_research_en","") if card.get("independent_research_english",{}).get("recommended_index") else ""),("independent_community_english",card.get("independent_community_english",{}).get("en_label","") if card.get("independent_community_english",{}).get("recommended_index") else ""),("zh_display",d),("zh_display_without_editorial_marker",bare)):
        if v and norm(v) not in seen:
            seen.add(norm(v));out.append((k,v))
    return out

def is_word_neighbor(ch: str) -> bool:
    # Han can be adjacent to Latin in a mixed-language sentence. Other letters
    # (including non-ASCII), numbers, marks, '_' and '-' prevent substring hits.
    return bool(ch and not HAN.fullmatch(ch) and (ch in "_-" or unicodedata.category(ch)[0] in "LNM"))

def edge_ok(text: str,start: int,end: int,form: str,scope: bool) -> tuple[bool,str]:
    f=norm(form)
    before=text[:start];after=text[end:]
    if re.search(r"[a-z]",f):
        # Do not extract a shorter term from a Unicode-hyphenated compound.
        if {before[-1:], after[:1]} & {"\u2010", "\u2011", "\uff0d"}:
            return False, "unicode_hyphen"
        if is_word_neighbor(before[-1:] ) or is_word_neighbor(after[:1]):
            return False,"latin_boundary"
        if f in EN_BROAD and f!=text:
            # Standalone 'rail' or acronym in a larger noun phrase must not be
            # mistaken for a specific concept. Accept complete-token query cues.
            left=before.rstrip()
            if left and is_word_neighbor(left[-1:]):
                prior=re.search(r"[\w-]+$",left)
                if prior is None or prior.group() not in EN_LEFT_CUES:
                    return False,"broad_single_word_context"
            right=after.lstrip()
            if right and re.match(r"[a-z\d]",right) and not re.match(r"(?:mean|means|in|and|or|vs|versus|is|are|of|for)\b",right):
                return False,"broad_single_word_context"
        return True,"full_latin_word"
    if len(f)<=2 and all(HAN.fullmatch(x) for x in f):
        if not scope:
            return False,"short_han_needs_rail_context"
        left_ok=not before or not HAN.fullmatch(before[-1]) or bool(LEFT_CUE.search(before))
        right_ok=not after or not HAN.fullmatch(after[0]) or bool(RIGHT_CUE.search(after))
        if not(left_ok and right_ok):
            return False,"short_han_uncertain_boundary"
        return True,"short_han_local_boundary"
    return True,"complete_han_surface_embedded"

def load_related_chinese(cards: dict[str,dict[str,Any]]) -> dict[str,dict[str,Any]]:
    """Two reviewed independent Chinese word forms, not aliases of card vocabulary."""
    path=Path(__file__).with_name(RELATED_FILE)
    if path.is_symlink() or not path.is_file():
        raise ValueError("独立中文词形旁证资源缺失")
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=RELATED_SHA:
        raise ValueError("独立中文词形旁证校验失败")
    def unique(pairs):
        obj={}
        for k,v in pairs:
            if k in obj:raise ValueError("独立中文词形旁证重复字段")
            obj[k]=v
        return obj
    rows=json.loads(raw,object_pairs_hook=unique)
    approved={"车票":("Q15306266","火车票","train ticket","第六十四条"),
              "站台":("Q325358","月台","railway platform","第五十一条、第七十七条第（十六）项")}
    fields={"query_word_form","related_card_id","related_card_title","source_title","source_code","source_url","source_locator","source_sha256","source_checked_at","source_published","source_effective","source_rights_basis","scope"}
    if not isinstance(rows,list) or len(rows)!=len(approved):
        raise ValueError("独立中文词形旁证数量错误")
    found={};seen=set()
    registered={norm(v) for c in cards.values() for _,v in forms(c)}
    for row in rows:
        if not isinstance(row,dict) or set(row)!=fields or any(not isinstance(v,str) or not v for v in row.values()):
            raise ValueError("独立中文词形旁证字段错误")
        word=row["query_word_form"]
        if word not in approved or word in seen:raise ValueError("独立中文词形旁证词头错误")
        seen.add(word)
        cid,zh,en,loc=approved[word]
        if (row["related_card_id"],row["related_card_title"],row["source_locator"])!=(cid,zh,loc):
            raise ValueError("独立中文词形旁证定位错误")
        if row["source_url"]!="https://xzfg.moj.gov.cn/front/law/detail?LawID=364" or row["source_code"]!="国务院令第639号" or row["source_title"]!="铁路安全管理条例" or row["source_sha256"]!="ea9ae5aa3d86f8ca4f7359685cee902fff6dba1efb8263b6832a71becac05fcb" or row["source_checked_at"]!="2026-12-29" or row["source_published"]!="2013-08-17" or row["source_effective"]!="2014-01-01" or row["source_rights_basis"]!="OFFICIAL_DOCUMENT_WORD_FORM_REFERENCE" or "不认定规范同义" not in row["scope"]:
            raise ValueError("独立中文词形旁证来源或范围错误")
        if word in registered or "铁路"+word in registered:
            raise ValueError("独立中文词形旁证与原卡索引冲突")
        if cid in cards:
            c=cards[cid]
            if (c["zh_display"],c["en_original"],c["source_license"])!=(zh,en,"CC0-1.0"):
                raise ValueError("独立中文词形旁证原卡错误")
            found[word]=row
        elif len(cards)==497:
            raise ValueError("独立中文词形旁证缺少目标卡")
    return found


class Navigator:
    def __init__(self,cards: list[dict[str,Any]]):
        self.cards={c["card_id"]:c for c in cards}
        self.index=[(cid,k,v,re.compile(re.escape(norm(v)))) for cid,c in self.cards.items() for k,v in forms(c)]
        self.related_chinese=load_related_chinese(self.cards)

    @staticmethod
    def result(status: str,reason: str,items: list|None=None) -> dict:
        return {"status":status,"reason":reason,"notice":NOTICE,"data_commit":BASE_COMMIT,"items":items or []}

    def search(self,query: str,rail_context: bool=False) -> dict:
        if not isinstance(query,str) or len(query)>MAX_QUERY or type(rail_context) is not bool:
            return self.result("INVALID_QUERY","输入须为不超过1000字符的文字与布尔铁路教育上下文。")
        text=norm(query)
        if not text:
            return self.result("NOT_FOUND","未输入词形。")
        if NEG.search(text):
            return self.result("CLARIFY","否定/排除语境，请明确实际要查的词；不会选择被排除项。")
        if OUT.search(text):
            return self.result("CLARIFY","有明显其他领域语境，请明确铁路教育用途。")
        if OP.search(text):
            return self.result("CLARIFY","此为术语导航，不提供操作、设计或检修指导；请改问概念。")
        eu=bool(EU_CONTEXT.search(text))
        china=bool(re.search(r"中国|(?<![\w-])china(?![\w-])",text))
        gb=bool(re.search(r"英国|(?<![\w-])(?:uk|british)(?![\w-])",text))
        if eu and (china or gb):
            return self.result("CLARIFY","问题混有欧盟与中国或英国地域，请先明确要查哪一来源语境。")
        scope=bool(rail_context or DOMAIN.search(text) or DOMAIN_PREFIX.search(text))
        body=DOMAIN_PREFIX.sub("",text,count=1)
        matches=[];weak=[]
        for cid,k,v,regex in self.index:
            # EU legal/statistical language is opt-in by explicit EU marker in the query.
            # Rail context alone is not permission to conflate jurisdictions.
            if self.cards[cid].get("source_region")=="EU" and not eu:
                continue
            if k == "independent_community_english" and body != norm(v):
                continue
            for m in regex.finditer(body):
                ok,boundary=edge_ok(body,m.start(),m.end(),v,scope)
                if not ok:
                    weak.append(boundary);continue
                matches.append((m.start(),m.end(),cid,k,v,boundary))
        if not matches:
            # A separate, complete railway-context source word form can lead to a
            # related community card without changing its name, rights, or index.
            word=body
            offset=0
            if word.startswith("铁路") and word[2:] in self.related_chinese:
                word=word[2:];offset=2
            if word in self.related_chinese:
                if not scope or eu or gb:
                    return self.result("CLARIFY","请明确中国铁路语境；独立中文词形旁证不是通用同义词或跨法域对译。")
                row=self.related_chinese[word];c=self.cards[row["related_card_id"]]
                item={k:c[k] for k in ("card_id","zh_display","en_original","scope","zh_name_basis","source_license","source_links","license_url","attribution_and_changes")}
                item["independent_related_chinese"]=dict(row)
                item["matches"]=[{"matched_field":"independent_related_chinese","source_form":word,"normalized_body_span":[offset,len(body)],"evidence":"RELATED_WORD_FORM_ONLY"}]
                item["evidence_label"]="RELATED_WORD_FORM_ONLY"
                return self.result("LEXICAL_CANDIDATE","独立中文文书词形仅提示可核对相关社区卡；不是原卡正式词形、规范同义或审定对译。请核对来源语境，不据此作法律或业务判断。",[item])
            if "short_han_needs_rail_context" in weak:
                return self.result("CLARIFY","短中文词形需确认铁路教育语境；请明确术语或启用铁路上下文。")
            if "short_han_uncertain_boundary" in weak or "broad_single_word_context" in weak or "unicode_hyphen" in weak:
                return self.result("CLARIFY","出现可能处于更长词中的词形，边界不确定。请明确词形。")
            return self.result("NOT_FOUND","没有完整可辨认的公开词形；不会猜测同义词。")
        if not scope:
            return self.result("CLARIFY","请明确铁路教育语境；同一词形可能用于其他专业。")
        maximal=[m for m in matches if not any(a[0]<=m[0] and m[1]<=a[1] and (a[0],a[1])!=(m[0],m[1]) for a in matches)]
        spans=sorted({(m[0],m[1]) for m in maximal})
        if any(a[1]>b[0] for a,b in zip(spans,spans[1:])):
            return self.result("CLARIFY","词形命中相互交叉，边界不明确。")
        groups={}
        for s,e,cid,k,v,boundary in sorted(maximal,key=lambda m:(m[0],-len(m[4]),m[2],m[3])):
            confidence=("LITERAL_EXACT_QUERY" if s==0 and e==len(body) else
                        "LITERAL_LOCAL_BOUNDARY" if boundary=="short_han_local_boundary" else
                        "LITERAL_EMBEDDED")
            hit={"matched_field":k,"source_form":v,"normalized_body_span":[s,e],"evidence":confidence}
            groups.setdefault(cid,[])
            if hit not in groups[cid]: groups[cid].append(hit)
        if len(groups)>MAX_ITEMS:
            return self.result("CLARIFY","候选过多，请拆分问题；不截断。")
        if ((china and any(self.cards[c].get("source_region")=="GB" for c in groups)) or
            (gb and any((self.cards[c].get("source_region")=="CN" or self.cards[c]["scope"].startswith("中国原刊")) for c in groups)) or
            (eu and any(self.cards[c].get("source_region")=="GB" or (self.cards[c].get("source_region")=="CN" or self.cards[c]["scope"].startswith("中国原刊")) for c in groups))):
            return self.result("CLARIFY","明确地区与候选来源语境不一致，须先确认地区。")
        # A bare original research term must not be generalized to mainline railway service.
        if any(m[2]=="10.12677/ojtt.2023.122014#term-service-quality" and m[4]=="服务质量" and RAIL_QUALITY_SCOPE.search(body[:m[0]]) for m in maximal):
            return self.result("CLARIFY","原刊“服务质量”仅限该地铁研究语境，不是铁路服务质量通用概念。可按需求查询本库完整词形“铁路旅客运输服务质量”或“铁路货物运输服务质量”；不自动认定同义，复合问题请拆分。")
        # Rank evidence strength then longer full literal; stable first mention
        # and ID for ties. No numeric probabilities or auto-choice.
        strength={"LITERAL_EXACT_QUERY":0,"LITERAL_EMBEDDED":1,"LITERAL_LOCAL_BOUNDARY":2}
        ordered=sorted(groups,key=lambda cid:(min(strength[h["evidence"]] for h in groups[cid]),
                    -max(h["normalized_body_span"][1]-h["normalized_body_span"][0] for h in groups[cid]),
                    min(h["normalized_body_span"][0] for h in groups[cid]),cid))
        items=[]
        for cid in ordered:
            c=self.cards[cid]
            item={k:c[k] for k in ("card_id","zh_display","en_original","scope","zh_name_basis","source_license","source_links","license_url","attribution_and_changes")}
            for k in ("source_region","source_doi","source_locator","zh_source_original","en_source_expansion","en_source_abbreviation","zh_name_source_links","zh_name_source_notice","en_verification_status","concept_evidence","source_publication_doi","zh_source_word_forms","source_context_links","source_context_notice","independent_research_english","independent_community_english"):
                if k in c:item[k]=c[k]
            item["matches"]=groups[cid]
            item["evidence_label"]=min((h["evidence"] for h in groups[cid]),key=strength.get)
            items.append(item)
        ambiguous=any(len({m[2] for m in maximal if (m[0],m[1])==span})>1 for span in spans)
        if ambiguous:return self.result("AMBIGUOUS_CANDIDATES","同一完整词形关联多张卡，不自动选定。",items)
        if len(items)>1:return self.result("MULTIPLE_CANDIDATES","多个字面候选，按证据类型和长度呈列，不判断概念关系。",items)
        reason = "仅字面导航线索，请核对原词、来源和语境；不等于正确答案。"
        if any(m["matched_field"] == "independent_community_english" for item in items for m in item["matches"]):
            reason += " 独立社区标签非铁路标准审定译名，不等于原卡正式英文。"
        return self.result("LEXICAL_CANDIDATE",reason,items)

def main() -> int:
    p=argparse.ArgumentParser(description="可选独立铁路教育词形导航（非语义）",allow_abbrev=False)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--find")
    mode.add_argument("--stdio",action="store_true")
    p.add_argument("--rail-context",action="store_true",help="调用者确认该问题属于铁路教育语境，仅用于CLI")
    args=p.parse_args()
    # CLI JSON is UTF-8 even when redirected under a legacy Windows code page.
    # Do not alter the stdio MCP transport's own encoding.
    if args.find is not None:
        configure = getattr(sys.stdout, "reconfigure", None)
        if configure is not None:
            configure(encoding="utf-8", errors="strict")
    if args.stdio and args.rail_context:p.error("--rail-context should be supplied in individual MCP tool calls")
    try:nav=Navigator(load_fixed_cards())
    except (ValueError,OSError,ImportError) as e:
        if args.stdio:print(str(e),file=sys.stderr)
        else:print(json.dumps({"status":"DATA_ERROR","reason":str(e),"items":[]},ensure_ascii=False))
        return 2
    def find_education_candidates(query: str,rail_context: bool=False)->dict[str,Any]:
        """字面导航铁路术语参考卡。rail_context仅在调用者明确铁路教育背景时设true；欧盟卡仅在问题明确包含欧盟/EU/European Union时纳入；返回候选及来源，非定义/专业/操作答案。选定社区英文标签只在明确铁路语境下完整词形查找，非审定对译；独立中文相关词形旁证仅在明确中国铁路语境下提供 related 候选，非规范同义或原卡词形。"""
        return nav.search(query,rail_context)
    if args.find is not None:
        print(json.dumps(find_education_candidates(args.find,args.rail_context),ensure_ascii=False,indent=2))
    else:
        from mcp.server.fastmcp import FastMCP
        from mcp.types import ToolAnnotations
        server=FastMCP("RailTerms Education Candidate Navigation",log_level="WARNING")
        server.tool(annotations=ToolAnnotations(readOnlyHint=True,destructiveHint=False,openWorldHint=False,idempotentHint=True))(find_education_candidates)
        server.run(transport="stdio")
    return 0

if __name__=="__main__":
    sys.exit(main())
