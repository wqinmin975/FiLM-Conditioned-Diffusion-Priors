# 终轮通读校稿报告（去 AI 味 + 语法体例修正）

- **对象稿件**：`_work/main_tbc.tex`（IEEE Transactions on Broadcasting）
- **标题**：Joint Power–Bandwidth–Semantic-Rate Allocation for Viewport- and Task-Aware Panoramic Video over TR 38.901-Parameterized Tile-Level Channels
- **基线版本**：`_work/main_tbc_before_proofread.tex`（落改前完整备份，115,430 B，1987 行）
- **本轮落改**：11 个精确替换块，行数 1987 不变；未触碰任何数值、公式、引用、表图题与文献题名
- **编译回归**：pdflatex 三遍，18 页，823,379 B；undefined citation/reference = 0，Overfull \hbox = 0，编译 Error = 0，`??` = 0

---

## 一、校稿判断

通读摘要、引言、相关工作、系统模型、联合分配、仿真结果、讨论局限与结论全稿后，判断：本稿论证立场鲜明、行文直接，不存在夸张形容词堆砌与口号式 AI 套话；残留的 AI 味主要集中在三类——**个别填充副词/形容词**（very / highly / substantial / remarkably）、**一处逗号粘连**、**一处术语重复与一处泛指代词指称过宽**。前两轮 Enago 两轮返修已消除真实语法错误，本轮只做收紧表达，不抹平原有论证节奏。

## 二、落改清单（11 块）

| # | 位置 | 原文 | 改后 | 类别 | 依据 / 说明 |
|---|---|---|---|---|---|
| 1 | 引言 贡献四（L186–187） | `rate allocation, so the gain is attributable to the bandwidth dimension` | `rate allocation. Thus, the gain is attributable to the bandwidth dimension` | 逗号粘连断句 | D-3 待裁定项 1；`TBC_Enago_Recheck_Report_zh.md` §5 建议接受断句；不涉 5.7/4.8 归因与任何数值 |
| 2 | 命题 1 独立校验（L884） | `the discrete slopes were non-decreasing` | `the discrete slopes were nondecreasing` | IEEE 前缀统一 | D-3 待裁定项 2；与上轮已统一的 L872–874 `nondecreasing` 同词同源（IEEE Editorial Style Manual：non- 前缀连写） |
| 3 | 鲁棒性·速率下限（L1597） | `the accuracy is slightly non-monotone` | `the accuracy is slightly nonmonotone` | IEEE 前缀统一 | 与第 2 项同一规则，正文内对齐；生物简介中的 `non-cooperative` 按规则未动 |
| 4 | 相关工作（L266） | `blockage for the very bands in which` | `blockage for the bands in which` | 去填充副词 very | `very` 在此只起强调、无信息增量 |
| 5 | 极限行为（L743） | `As b→∞ (a highly efficient encoder)` | `As b→∞ (an efficient encoder)` | 去填充形容词 highly | `highly` 无额外度量含义 |
| 6 | 极限行为（L755） | `but at very small b` | `but at small b` | 去填充副词 very | 同第 4 项 |
| 7 | 仿真配置（L1012） | `active rather than slack for a substantial fraction of tiles` | `active rather than slack for a large fraction of tiles` | 去填充形容词 substantial | 表述收紧，不改变容量处于紧约束的结论 |
| 8 | 时间连续性（L1469） | `worth a substantial part of the total gain` | `worth a large part of the total gain` | 去填充形容词 substantial | 同第 7 项 |
| 9 | 鲁棒性·CSI（L1556） | `remarkably insensitive to CSI error` | `insensitive to CSI error` | 去填充副词 remarkably | 去掉主观拔高；0.5 点的敏感度结论由表 IV 与图 6 数据支撑，无需程度副词修饰 |
| 10 | 引言 第三点（L125–126） | `a fading channel parameterized by TR 38.901, where the equivalent tile gains under that TR 38.901-parameterized channel span 43 dB` | `…where the equivalent tile gains under that channel span 43 dB` | 去术语重复 | 同一句内 `TR 38.901-parameterized` 两次出现，删第二次；43 dB / 27.8 dB 分位数保留 |
| 11 | 归因分析（L1149） | `Everything therefore rests on the contrast between B4 and B5` | `The attribution therefore rests on the contrast between B4 and B5` | 收紧泛指代词 | `Everything` 指称过宽；改为与本段主语 `the attribution` 一致的精确指称，逻辑不变 |

## 三、编译与完整性回归

| 检查项 | 结果 | 基线对照 |
|---|---|---|
| 编译 | 三遍通过，18 页，`main_tbc.pdf` 823,379 B | 基线 18 页 / 823,421 B |
| Undefined citation / reference | 0 | 0 |
| Overfull \hbox | 0 | 0 |
| 编译 Error（`!`） | 0 | 0 |
| `??` 未解析标记 | 0 | 0 |
| 引用键 / `\bibitem` | 23 / 23，双向孤儿 0 | 23 / 23 |
| 首现引用顺序 | 单调 [1]–[23]（本轮未改任何 `\cite`，顺序沿用基线） | 单调 |
| 摘要词数 | 摘要正文本轮零改动；去宏口径 240 词，≤250 | 基线 232（源）/254（去宏）/252（PDF） |
| 字体告警 | 仅 3 条 `OT1/ptm/m/scit` undefined | IEEEtran 模板既有项，历史各轮一致 |

## 四、明确保留、未改动的内容

- **全部数值与结论**：57.2% 容量截断；76.0% (B1) / 73.8% (B0) → 86.4%；配对增益 10.5 点（±2.1，十种子全正）；带宽回收 5.7、联合回收 4.8；SLSQP 参考 gap 0.14–0.65%、最差 3.0%；32 tiles 5.0 ms；0.8 W 下最多再省 0.1 W（AWGN）/ 0.05 W（UMi），≥8×/16×；以及表 IV / 图 6 全部消融数字，原样保留。
- **公式、`\cite` / `\ref` / `\eqref`、表题图题、参考文献题名、作者简介与 ORCID**：一律未动。
- **therefore（30）/ hence（8）/ thus（4）等连接词**：逐条复核均承载真实因果或前提→结论关系，属于数学-工程论文的标准表述，未批量删除；仅在指称过宽处随第 11 项收紧。
- **按前两轮裁定保留**：被动语态、`To our knowledge,` 范围限定、`i.e.\` / `e.g.\` 后省略逗号体例、RSMA 专名 `rate splitting multiple access`、技术术语 `robust`、文献题名内的 `waterfilling` / `360-degree` 等。

## 五、遗留待裁定（本轮未扩面）

1. **L119 单 em-dash**（R13）：`capacity---a rate-weighted deficit` 为全文唯一成对之外的破折号，前两轮列为体例可选项，未改。
2. **可选逗号**：L100、L190、L614 等 9 条可选逗号/分号，两席建议保留现状。
3. **`et al.` 斜体/正体**：L268 `\emph{et al.}` 与 L1756 正体 `et al.` 一处两写，属体例选择，未统一。
4. **生物简介** `non-cooperative`：与正文 `non-` 前缀规则同族，按“简介不动”规则保留原拼式。

> 送 Enago 复检的建议沿用 Recheck 报告 §6：96% 伪差异来自 `.tex` 源被 LaTeX 标记切分；如需压低评分，改送编译后 PDF 或纯文本复核，再按真错清单定稿。

## 六、文件落点

- 落改源文件：`_work/main_tbc.tex`；最新编译 PDF：`_work/main_tbc.pdf`
- 落改前备份：`_work/main_tbc_before_proofread.tex`
- 编译日志：`_work/proof_pass1.log`、`proof_pass2.log`、`proof_pass3.log`
- 投稿包 `TBC_submission_package_revised.zip` 与主交付 PDF 已按本轮 tex/pdf 同步刷新，figs 与 IEEEtran.cls 沿用原包（尺寸逐件一致）。
