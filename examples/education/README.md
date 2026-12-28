# 从站点标题回查 Wikidata

这个独立示例只随源码工作目录使用。安装包与默认五个工具保持原样。在仓库根目录执行以下命令，比较两个相似的英文字段，观察返回的 QID、中文站点标题和固定版本链接。

```sh
python examples/education/metadata_demo.py --lookup "passenger railroad car"
python examples/education/metadata_demo.py --lookup "passenger train"
python examples/education/metadata_demo.py --lookup 月台
```

命令行查询只需 Python 3.11 或以上。安装项目依赖后，也可让本地 MCP 客户端启动独立进程，命令为 Python 解释器，参数依次为脚本绝对路径和 `--stdio`。唯一工具 `lookup_metadata` 的示例输入为 `{"query":"Q325358"}`。不用时移除该示例进程。试验命令为 `python examples/education/check_demo.py`。

15 项中有 4 项在所列版本未见中文站点标题，原样留空。空白查询不匹配。重名时列出全部匹配项目，不推断同义关系，不扩展别名。仅完整匹配 QID、英文标签或中文维基百科站点标题，忽略首尾空白和大小写。站点标题用于定位，不能认作专业译名。示例不提供标准定义、运行规则或安全建议。查询不联网，原样返回固定链接供自行核对。文件校验失败时停止，不能指定其他数据文件。

## 来源与许可

- facts.tsv 来自 Wikidata contributors。各行 permalink 指向该项目的固定修订。直接选录项目编号、英文主标签和中文站点标题，保留修订号，生成链接并标注来源许可。依据 [Wikidata 许可政策](https://www.wikidata.org/wiki/Wikidata:Licensing)，上述结构化数据适用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，可复制、修改、再分发，建议保留溯源信息。未包含维基百科正文、媒体、描述或外部页面。CC0 不保证准确性或第三方权利，不构成官方背书。
- 本目录的 Python 示例、测试和本文按仓库 [Apache-2.0](../../LICENSE) 提供，保留 [NOTICE](../../NOTICE)。此软件许可不改变上游数据的权利状态。
