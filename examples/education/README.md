# 离线教育示例

先读[铁路入门知识卡](KNOWLEDGE-CARDS.md)，可查看 11 项通俗概念与区别、原始来源和各自许可；非审定术语，随源码阅读，不包含在 Python 安装包。

补充阅读：[第二组 20 张知识卡](KNOWLEDGE-CARDS-2.md)，共 31 张教育卡。两组均可通过下述独立查询示例读取。

再补充：[第三组 25 张知识卡](KNOWLEDGE-CARDS-3.md)，内容增至 56 张。三组均可通过下述独立查询示例读取。

继续补充：[第四组 25 张知识卡](KNOWLEDGE-CARDS-4.md)，总计 81 张。四组均可通过下述独立查询示例读取。

英国监管与铁路服务独立来源：[第五组 16 张知识卡](KNOWLEDGE-CARDS-5-GB.md)，总计 97 张。五组均可通过下述独立查询示例读取；英国地区词形不作为大陆专业标准。

新增：[第六组 10 张研究词形知识卡](KNOWLEDGE-CARDS-6.md)，总计 107 张。六组均可通过下述独立查询示例读取。

新增：[第七组 14 张铁路技术基础知识卡](KNOWLEDGE-CARDS-7.md)，总计 121 张。七组均可通过下述独立查询示例读取。

新增：[第八组 14 张欧盟客运与统计语境知识卡](KNOWLEDGE-CARDS-8-EU.md)，总计 135 张。八组均可通过下述独立查询示例读取；欧盟原始文书语境与中国术语隔离。

新增：[第九组 20 张欧盟铁路市场与公共客运治理知识卡](KNOWLEDGE-CARDS-9-EU.md)，总计 155 张。九组均可通过下述独立查询示例读取；新增制度概念仅供特定原始文书语境学习。

新增：[第十组 17 张中国铁路运输物流与客运服务研究知识卡](KNOWLEDGE-CARDS-10.md)，总计 172 张。十组均可精确查询及字面候选导航。

新增：[第十一组 28 张中国大陆正式铁路法律文书中文知识卡](KNOWLEDGE-CARDS-11-CN.md)，总计 200 张。十一组均可精确查询及字面候选导航；未核实正式英译的中文原词形保持英文留空。

新增：[第十二组 14 张中国铁路工务、车辆与运输统计基础知识卡](KNOWLEDGE-CARDS-12-CN-CORE.md)，总计 214 张。十二组均可精确查询及字面候选导航。10 张保留同源研究英文词形（非官方审定译名），4 张英文未核实留空。

新增：[第十三组 10 张旅客信息服务、通信与客运设施基础知识卡](KNOWLEDGE-CARDS-13-CN-INFO.md)，总计 224 张。十三组均可精确查询及字面候选导航；分别保留原刊和正式文书权利，3 张同源研究英文词形、7 张未核留空。

新增：[第十四组 19 张车辆、运输统计与轨道基础知识卡](KNOWLEDGE-CARDS-14-CN-VEH-STAT.md)，总计243张。十四组均可精确查询及字面候选导航；9张研究卡中8张同源研究英文、1张英文未核，10张正式法律文件卡英文未核。仅一般教育识读，不推定官方译名、现行规则或统计合规。

已发布0.1.0安装包固定224条，见[安装说明](../../packaging/education-companion/README.md)与[安装归档](../../releases/0.1.0/)，源码243条不会自动写入该包。历史上如希望不依赖源码目录直接启用两项教育 MCP，可按[固定 214 卡版本的独立教育包公开源码构建配方](https://github.com/Tuo-xie/RailTerms-MCP-Preview/tree/781645e8a7db7ce06b6512739589f65d02243f49/packaging/education-companion)检出该配方提交并在本地构建；该历史配方当时尚未正式分发教育安装归档，默认主包五工具保持不变。该配方固定 214 卡资源，不会自动更新到后续卡片版本。

## 查询 243 张铁路入门知识卡（独立可选）

从源码目录用 Python 3.11 或以上按完整词形查询；返回通俗解释、区别、名称/语境限制、来源链接及完整归属说明。不需要网络或新增依赖。

```sh
python examples/education/card_demo.py --lookup 人公里
python examples/education/card_demo.py --lookup "passenger train"
python examples/education/card_demo.py --lookup Q830565
python examples/education/card_demo.py --lookup "10.12677/sd.2020.101002"
python examples/education/card_demo.py --lookup "10.12677/sd.2020.101002#keyword-2"
python examples/education/card_demo.py --lookup 铁路车站
python examples/education/card_demo.py --lookup "10.3390/logistics5010011#term-supply-chain"
python examples/education/card_demo.py --lookup 轮对
python examples/education/card_demo.py --lookup "10.12677/sd.2023.135160#term-user-satisfaction"
python examples/education/card_demo.py --lookup CAPEX
python examples/education/card_demo.py --lookup "Capital expenditure"
python examples/education/card_demo.py --lookup GB-ORR-failed-to-calls
python examples/education/card_demo.py --lookup 出行服务
python examples/education/card_demo.py --lookup "10.12677/ojtt.2024.131004"
python examples/education/card_demo.py --lookup ATS
python examples/education/card_demo.py --lookup "Automatic Fare Collection"
python examples/education/card_demo.py --lookup 无线通信系统
python examples/education/card_demo.py --lookup EU-2021-782-3-20
python examples/education/card_demo.py --lookup 列车公里
python examples/education/card_demo.py --lookup EU-2012-34-3-2
python examples/education/card_demo.py --lookup EU-2007-1370-2-m
python examples/education/card_demo.py --lookup 空箱调运
python examples/education/card_demo.py --lookup "10.12677/mse.2026.152042"
python examples/education/card_demo.py --lookup 服务质量
python examples/education/card_demo.py --lookup 行李票
python examples/education/card_demo.py --lookup CN-L-1
python examples/education/card_demo.py --lookup 车轴
python examples/education/card_demo.py --lookup CN-CORE-04
python examples/education/card_demo.py --lookup 乘客信息系统
python examples/education/card_demo.py --lookup CN-INFO-06
python examples/education/card_demo.py --lookup 电力机车
python examples/education/card_demo.py --lookup CN-STAT-05
python examples/education/card_demo.py --lookup "Track Board"
```

明确启用独立 MCP 客户端时，使用 Python 解释器和脚本绝对路径，附 `--stdio`；唯一只读工具 `lookup_education_card`，示例输入 `{"query":"A.V-06"}`。不改变默认五工具、原 `lookup_metadata` 或安装包。移除此独立进程即可关闭。

只匹配完整卡片 ID（QID、前两组论文 DOI 加原刊关键词顺序 `#keyword-N`、第三、四、六、七、十组论文 DOI 加原英文词形小写连字符标识 `#term-...`、国际统计条目编号、英国来源 GB-ORR-英文词头小写连字符标识、欧盟文书条款卡编号 EU-...、中国正式法律文书卡编号 CN-F-/CN-P-/CN-L-...、第十二组独立卡编号 CN-CORE-...、第十三组独立卡编号 CN-INFO-...、第十四组独立卡编号 CN-VEH-/CN-STAT-/CN-TRACK-...）、裸论文 DOI、中文教学显示名或英文原词形。旧裸 DOI 仍可查询；同一篇论文有多个词形时返回 `AMBIGUOUS` 和全部卡片，不自动选择，再按唯一卡片 ID 查询即可。空白、任意长句、未收录简称或未命中均无解释。第五组保留ORR原刊词头及明确提供的四个展开形式，按完整词形查同一卡；不推断一般同义。英国监管语境独立，中文均为编辑拟称，不是官方中译或大陆审定术语；保留 OGL UK 3.0、Crown copyright 2026、官方来源与改写说明。中文编辑拟称、跨来源中文教学名与中文教学限定保留可见标记，第三、四组研究条目保留原刊具体词形定位和名称依据，不将原刊摘要/题名上下文伪作独立关键词；中文旁证链接单列，原刊许可不覆盖旁证来源。第四组既有卡补证仅供阅读，不新增卡或改写旧卡。第六组单列原刊中文词形，完整原词与教学限定显示名均可查同一卡；返回实际限制，不自动推断同义。城市公共交通、文化和政策研究不等于国铁规范或现行政策；公交化列车英文原词形范围宽泛。第七组保留完整原刊英文词形、明确同源 ATS/AFC 缩写及展开词形，原刊中文与四项教学限定均可查，不推断其它词形。信号、通信、电气化和车辆卡仅识读基础概念与原刊/城轨语境，不构成国铁标准、现场安全依据或设计操作指导。第八组限欧盟2021/782客运及2018/643统计原始法律文书的教育识读，中文均为编辑拟称；保留 EUR-Lex legal-document reuse 独立描述性权利类型、官方政策链接和各自条款定位，不将CELEX号或文书/政策链接视为词条ID，不宣称现行法规、法律意见、权利、责任、合规或中国术语。第九组限欧盟2012/34原始铁路市场与2007/1370公共客运治理文书语境，保留明确数字或字母条款卡编号、原文定位与同一独立再利用依据；后者横跨铁路、其他轨道和道路客运，不推断同义、现行权利或操作合规。第十组中国铁路运输、物流和城市轨道交通/客运服务研究卡逐篇保留原词形定位、署名和许可；中文编辑拟称非原刊中文，教学限定及明确原中文词形保留，空箱调运原刊英文关键词 Empty Container Transportation 可查，题名/摘要 Empty Container Dispatching 仅定位不作别名。不得据此推定正式译名或现场运营。研究和统计单位仍有语境限制。第十一组仅限三份中国正式法律文书原公布版本中文教育识读；保留原文中文词形、发布机关、版本、条款与独立权利依据 PRC Copyright Law Article 5(1) official legal-document exclusion，不是通用网站许可或 CC0/CC BY。5个卡片对应文书明确概念关系，其余23个是实际词形与独立教育概括，不冒充法条定义。官方英文尚未核实，返回空值及 `en_verification_status=UNVERIFIED_OFFICIAL_ENGLISH`，空值或未核标记不作检索词，不推断英文译名、当前权益或操作。原文书/权利链接不作卡片ID。第十二组限七篇中国铁路、城轨和交通统计原刊教育识读。10个同源研究英文词形返回 `SOURCE_RESEARCH_WORD_FORM`，不是官方译名；4个未核独立同源英文返回空值与 `UNVERIFIED_RESEARCH_ENGLISH`，不查询这些标记或推断同义。逐篇保留 CC BY 4.0 署名、具体词形定位和 `source_publication_doi`，后者仅出处，不增加旧 DOI 查询结果。内燃机车的 Diesel Locomotive 限原刊柴油语境；无砟轨道是总类，与双块式无砟轨道精确分列。旧未收录车轴/Axle 已新增确切原刊词形。第十三组4张原刊研究卡及6张正式部门规章卡独立保留原刊CC BY4.0或法律文书排除依据；3个同源研究英文、1个未核研究英文与6个未核官方英文按状态区分。通信系统、传输系统、广播系统原刊泛称只留作出处，不作额外别名；完整教学名及明确原刊英文可查，英文不是官方译名。2018、2026部门规章同词旁证单独标记，不能扩大原刊许可或推定现行权益。第十四组车辆、运输统计、轨道卡保留实际词形、原刊CC BY4.0或正式法律文书独立权利依据（另给原创教育释义CC BY4.0）；中文泛称动车、拖车仅出处，不作别名；英文未核返回空值，关键词、题名和摘要实际词形分别定位，不推断缩写或单数。统计指标不复用实际数据、公式或报表，原刊DOI仅出处，不增旧DOI查询结果。数据唯一来源是随附的十四个固定摘要 `KNOWLEDGE-CARDS.md`、`KNOWLEDGE-CARDS-2.md`、`KNOWLEDGE-CARDS-3.md`、`KNOWLEDGE-CARDS-4.md`、`KNOWLEDGE-CARDS-5-GB.md`、`KNOWLEDGE-CARDS-6.md`、`KNOWLEDGE-CARDS-7.md`、`KNOWLEDGE-CARDS-8-EU.md`、`KNOWLEDGE-CARDS-9-EU.md`、`KNOWLEDGE-CARDS-10.md`、`KNOWLEDGE-CARDS-11-CN.md`、`KNOWLEDGE-CARDS-12-CN-CORE.md`、`KNOWLEDGE-CARDS-13-CN-INFO.md`、`KNOWLEDGE-CARDS-14-CN-VEH-STAT.md`；任一文件缺失或校验失败拒绝启动，不能指定其他文件。每次返回的上游归属和许可保留原卡说明，软件 Apache-2.0 不改变其权利。

真实 SDK 验收：`python examples/education/check_cards.py`（使用现有 MCP 依赖）。

## 自然问句中的已知词形（独立可选）

[字面候选导航使用说明与独立验收](README-candidate-navigation.md)：可从含已知词形的自然问句返回243张固定卡片的字面候选及来源（34张EU卡仅明确欧盟语境时纳入），再按卡片 ID 使用精确查询。它仍不是语义问答，未启用时不改变默认或现有查询服务。

## 从站点标题回查 Wikidata

这个独立示例只随源码工作目录使用。安装包与默认五个工具保持原样。在仓库根目录执行以下命令，比较两个相似的英文字段，观察返回的 QID、中文站点标题和固定版本链接。

```sh
python examples/education/metadata_demo.py --lookup "passenger railroad car"
python examples/education/metadata_demo.py --lookup "passenger train"
python examples/education/metadata_demo.py --lookup 月台
```

命令行查询只需 Python 3.11 或以上。安装项目依赖后，也可让本地 MCP 客户端启动独立进程，命令为 Python 解释器，参数依次为脚本绝对路径和 `--stdio`。唯一工具 `lookup_metadata` 的示例输入为 `{"query":"Q325358"}`。不用时移除该示例进程。试验命令为 `python examples/education/check_demo.py`。

15 项中有 4 项在所列版本未见中文站点标题，原样留空。空白查询不匹配。重名时列出全部匹配项目，不推断同义关系，不扩展别名。仅完整匹配 QID、英文标签或中文维基百科站点标题，忽略首尾空白和大小写。站点标题用于定位，不能认作专业译名。示例不提供标准定义、运行规则或安全建议。查询不联网，原样返回固定链接供自行核对。文件校验失败时停止，不能指定其他数据文件。

## 查询中国交通研究关键词

在源码根目录运行独立命令，只需 Python 3.11 或以上。

```sh
python examples/education/research/lookup.py --lookup 空铁联运
python examples/education/research/check.py
```

按原中文或英文关键词完整匹配，忽略首尾空白与大小写。五组关键词来自三篇论文，输出保留作者、出处、许可及语境。英文题名片段只供定位，不参与检索。重名时返回所有匹配行，空白或未命中返回空列表。此命令不读取 Wikidata 表，不注册 MCP 工具，不提供操作建议。

## 来源与许可

- [研究关键词表](research/keywords.tsv)的原刊材料适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。请保留[完整署名、出处、修改说明与权利边界](research/ATTRIBUTION.md)，不得把论文材料改标为 CC0 或软件许可。

- facts.tsv 来自 Wikidata contributors。各行 permalink 指向该项目的固定修订。直接选录项目编号、英文主标签和中文站点标题，保留修订号，生成链接并标注来源许可。依据 [Wikidata 许可政策](https://www.wikidata.org/wiki/Wikidata:Licensing)，上述结构化数据适用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，可复制、修改、再分发，建议保留溯源信息。未包含维基百科正文、媒体、描述或外部页面。CC0 不保证准确性或第三方权利，不构成官方背书。
- 本目录的 Python 示例、测试和本文按仓库 [Apache-2.0](../../LICENSE) 提供，保留 [NOTICE](../../NOTICE)。此软件许可不改变上游数据的权利状态。

独立非官方术语参考工具的下载安装说明见 [packaging/education-companion](../../packaging/education-companion/README.md)，旧固定214条配方历史链接保持不变。
