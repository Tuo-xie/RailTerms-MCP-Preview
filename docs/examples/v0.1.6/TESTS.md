# RailTerms 0.1.6 直连记录

固定提交 bfd0b4ac06c0a713872b254dfd081979f8a5cd50，官方 SHA256SUMS 与本地 wheel 一致，SHA256 为 b4b585bc4a797141e9364024db719f0989b1381ed0cb802385a84a658588f1b7。已对比安装目录内 26 个包文件与 wheel，字节一致。Linux x64、Python 3.12.16、mcp 1.29.0、railterms-mcp-reference 0.1.6。

按教程顺序用现有虚拟环境启动 evidence.py，8 次命令均成功，共 16 次真实 stdio 工具调用。结果字段断言通过。

|输入|观察结果|
|---|---|
|轨枕|CN-CORE-01，sleepers|
|月球磁轨旅行券|精确和导航均 NOT_FOUND|
|只写了“正线”，能确定是哪个领域吗？|精确 NOT_FOUND，导航 CLARIFY|
|Ballastless Track|CN-CORE-04，原卡英文空，独立研究 DOI 10.12677/hjce.2025.145117|
|CN-CORE-01 --as-of 2026-12-29|两条均 UNKNOWN、AFTER_CHECK_DATE、stale=true|
|高铁无轨站|新增 CN-PUB-01，标准 NO_REFERENCES。对照 0.1.5 缺少该新增卡文件|
|火车头|两端 NOT_FOUND，无本地提示|
|--railway 火车头|原结果不变，仅追加本地待确认 CN-VEH-06|

两份客户端 JSON 可解析，Bash 示例通过语法检查。依赖 pydantic_settings 对 lifespan 输出注解警告到 stderr，未影响 JSON。复用已安装环境，未实测全新安装、Windows、客户端或模型。未测试其他可选口语词。仅供教育查源。
