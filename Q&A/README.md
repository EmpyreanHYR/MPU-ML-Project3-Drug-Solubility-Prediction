# Q&A — COMP6133 Group 08 答辩问答（中英对照）

本目录是答辩问答的唯一维护位置。完整手册见
[COMP6133_Group08_答辩问答手册_中英对照.md](COMP6133_Group08_答辩问答手册_中英对照.md)。

## 内容

- **黄耀荣新版（2026-12-04，当前26页版的第12–20页）**：
  - **当前主讲稿**：[精简中英对照TXT](COMP6133_Group08_YaorongHuang_英文汇报稿.txt)。已按最新反馈删减防御性表达，在线汇报按 N 打开的备注窗口同步使用此稿；发布副本见 `presentation/notes/YaorongHuang-script-bilingual.txt`。
  - [完整讲解参考稿·中英对照](COMP6133_Group08_YaorongHuang_新版汇报稿_中英对照.md)（[PDF](COMP6133_Group08_YaorongHuang_新版汇报稿_中英对照.pdf)，[可打印HTML](COMP6133_Group08_YaorongHuang_新版汇报稿_中英对照.html)）：较早的完整讲解版，英文约900词，用于理解与扩展，不作为当前主讲稿。
  - [逐页要素详解与答辩·中英对照](COMP6133_Group08_YaorongHuang_逐页要素详解与答辩_中英对照.md)（[PDF](COMP6133_Group08_YaorongHuang_逐页要素详解与答辩_中英对照.pdf)，[可打印HTML](COMP6133_Group08_YaorongHuang_逐页要素详解与答辩_中英对照.html)）：逐页解释所有内容要素，含34组双语问答、各折实际配置、全13方法表、公式与答辩禁语。优先用于当前版本。
- 76 题，按 0–8 章与附录 A–F 组织；每题含中文 30 秒回答、English answer、关键数字、可能追问、主答人与证据位置。
- 0.6 节是全场唯一数字口径表；0.7 节列出四条必须主动说明的高危口径。
- 附录：A 数字速查、B 13 模型总表、C 术语、D 证据索引、E 禁语、F 答辩前 24 小时清单。
- **深挖版**：[ExtraTrees–TabPFN 算法与选型](COMP6133_Group08_答辩深挖_ExtraTrees_TabPFN算法与选型.md)。覆盖 869 特征、母体加权、TabPFN 冻结推理、凸组合、TreeSHAP、温度因果；每题“为什么”都落到机制/证据/边界，并单独标注 0.6831 与 0.6760 的层级差异。适合 Unit 3 逐页准备与追问，不替代手册的 30 秒答案。
- **打印速查（每人一份，格式统一）**：4 页 A4，只保留最可能被问的 10 题，每题含“30 秒回答 / 关键数字 / 加分一句 / 别说”，适合打印后逐题背。
  - Unit 1 问题定义·数据·评估协议｜[宋嘉韵 Jiayun Song](COMP6133_Group08_JiayunSong_答辩10题速查_打印版.md)（[PDF](COMP6133_Group08_JiayunSong_答辩10题速查_打印版.pdf)）
  - Unit 2 SOLAR-H·对比·温度消融｜[余春生 Chunsheng Yu](COMP6133_Group08_ChunshengYu_答辩10题速查_打印版.md)（[PDF](COMP6133_Group08_ChunshengYu_答辩10题速查_打印版.pdf)）
  - Unit 3 融合·结果·可解释性与因果｜[黄耀荣 Yaorong Huang](COMP6133_Group08_答辩10题速查_打印版.md)（[PDF](COMP6133_Group08_答辩10题速查_打印版.pdf)）
  - Unit 4 系统·应用·局限｜[何昊阳 Haoyang He](COMP6133_Group08_HaoyangHe_答辩10题速查_打印版.md)（[PDF](COMP6133_Group08_HaoyangHe_答辩10题速查_打印版.pdf)）

## 使用与修改规则

1. 先改 0.6 的数字口径表，再改题目；任何数字必须能在 `../Report_final/`、`../presentation/` 或 `../output/` 中找到出处。
2. 主模型口径：0.6668，较基础 ExtraTrees 低 0.0801（10.73%）；8.54% 只用于 Rich ET 阶段。
3. 显著性只说对基础 ExtraTrees 显著；对 Rich ET / TabPFN 的配对区间跨零。
4. 33 个留出母体只描述为未报告的盲测库，不声称已验证。
5. 新增题目沿用现有格式：`### Qxx`、中文回答、English answer、关键数字、可能追问。

最后更新：2026-12-04
