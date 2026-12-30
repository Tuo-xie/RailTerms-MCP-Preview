# 标准及文书关联查询

0.1.18 参考版保留 0.1.17 的三项查询协议、497 张术语卡与 342 条关联。新增 Q187956 的交运发〔2023〕116号原词定位，共 343 条关联，覆盖 235 张卡。全部原关联保持不变；候选词形旁证独立于本索引。标准题录、法规、政策及统计文书来源按各项核验记录整理；未复制标准正文、未认定官方释义，不推定开放授权。关联不是标准定义或适用性判断。

## 使用

Linux/macOS通用命令（macOS未实机验证）：
```sh
railterms-standards --lookup 轨枕
railterms-standards --lookup CN-CORE-13 --as-of 2026-01-01
railterms-standards --stdio
```
Windows PowerShell 使用对应虚拟环境的 `Scripts\railterms-standards.exe`，其余参数相同（Windows未实机验证）。

MCP 服务独立于原两服务，客户端添加对应虚拟环境绝对命令路径及 `--stdio`。只提供只读工具 `lookup_standard_references(query: str, as_of: str | None = None)`。query 为现有唯一卡 ID 或完整中文显示名，不做别名猜测；独立英文研究和社区标签属于词卡检索补证，不加入标准关联索引；as_of 采用 YYYY-MM-DD。已知术语但无已核关联时返回 NO_REFERENCES，未知词返回 NOT_FOUND，歧义返回 AMBIGUOUS 且不返回关联，非法参数返回 INVALID_QUERY 或 MCP 参数校验错误。启动本地固定资源完整性校验失败时拒绝查询。

## 关联层含义

| relation | 证据边界 |
| --- | --- |
| EXACT_WORD_FORM | 官方文书已核短词形出现及定位，不声称官方定义 |
| TITLE_MATCH | 官方题录题名关联，不声称正文有该独立词条 |
| TOPIC_RELATED | 主题相关，未核独立词条定位 |
| WORD_FORM_VARIANT | 官方来源有相关词形，不自动等同 |

每条记录独立保留 `reference_code`、题名、类型、`locator`（未知为null）、发布/施行/废止日期、`status_at_check`、`checked_at`、替代版本及修改/局部废止公告、官方出处网址与权利依据。不同版本不合并；修改公告只有事件日期时原样保存 `date`，不推定其发布日或生效日。局部废止不等于整本标准废止。

默认查询 `as_of=null`，`status_as_of` 只反映各项明确核验日的已核状态；`status_basis=SNAPSHOT_ONLY`，不是实时。指定等于核验日时返回当日记录；晚于核验日一律 UNKNOWN、stale=true；早于核验日仅明确的废止日期或发布后但尚未施行的已核日期支持推断，否则 UNKNOWN，不能因缺失日期预设现行/废止。原始 `status_at_check` 与 date 字段保持独立，不被 as_of 覆盖。

`rights_basis=PUBLIC_METADATA_REFERENCE_ONLY` 仅限官方题录/公告元数据导航，不表示获得标准正文再分发许可；`OFFICIAL_DOCUMENT_WORD_FORM_REFERENCE` 指已核官方文书短词形事实及出处，不宣称整个网站或全部文书开放授权。查询不联网，不下载或导出标准正文；不作为现场、设计、施工、维护、合规及安全决策依据。
