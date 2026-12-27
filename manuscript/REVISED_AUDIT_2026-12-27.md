# FALCON 主稿全面体检与修订记录（2026-12-27）

- **基准稿件**：`main_tmp.pdf`（15 页，2026-12-27 01:37 编译）及其源码 `main.tex`（1794 行）
- **修订产出**：`main_revised.tex` / `main_revised.pdf`（16 页，pdflatex 0 error / 0 undefined / 0 Overfull）
- **核验依据**：E12 held-out 全部 11 个方法 × 3 seed 的聚合与逐 seed CSV；核心源码 `metrics.py`、`significance.py`、`channel.py`、`receiver/diffusion_cond.py`；联网核实 21 条参考文献（Crossref / arXiv / IEEE Xplore / 3GPP / AAAI，查询日期 2026-12-27）
- **前置闸门（标注假设）**：学科＝通信与机器学习；层次＝期刊投稿（TMLCN，源码注释与 Sec. VII 明示，非学位论文）；引用格式＝IEEE；截止时间＝未提供；当前阶段＝六阶段地图第 5 阶段「修改查重」。项目已有 `REVIEW_BACKLOG.md` 与 `PRE_SUBMISSION_REVIEW.md` 作为进度档案，本轮沿用不另建。
- **合规口径**：修订仅覆盖稿件层（定义、推导常数、文字表述、数值口径、参考文献与排版）；凡涉事实/数据/观点归属的新增结论均未擅改，统一列入「待作者确认」（G06）；未生成或伪造任何文献、数据或实验结论（B02/B03）。

---

## 一、已修订问题（CRITICAL 10 项）

| # | 位置 | 问题 | 修订 |
|---|---|---|---|
| C1 | Sec. VI-D | PSNR 公式写 `10log10(‖z‖²/(d·MSE))`，与代码 `metrics.psnr` 的 `10log10(mean(z²)/MSE)` 差一个 `d` 因子；且「Recon 与 PSNR 排序一致、PSNR 负仅当 Recon 近零」与表内数据不符 | 改用与代码一致的 `Ref/MSE` 定义，补未截断关系 `PSNR=-10log10(1-Recon)`、截断与算术平均导致的负 PSNR 与正 Recon 共存解释，并注明消融表存在局部逆序（A4） |
| C2 | Claim 1、Sec. III-B、Prop.2、Eq. (gapbound)、代理项、Prop.3 上界（共 9 处） | 式 (gapbound) 写 `4L_c²W₂²+4ε_approx²`，而证明草拟给出 `2L_c²W₂²+2ε_approx²` | 全部统一为系数 2，并在证明末补两次 `‖a+b‖²≤2‖a‖²+2‖b‖²` 的常数推导 |
| C3 | Sec. V-B | 由 `(A5) c⊥X|Z_R` 推出 `I(X;c|Ẑ_R)=0` 不成立：条件于 Ẑ_R（Z_R 的噪声观测）可打开 X 与 c 之间的路径 | 改为直接以 `I(X;c|Ẑ_R)=0` 为更强假设，并显式说明其不由 (A5) 推出 |
| C4 | 摘要、Claim 1、Sec. III-B、Sec. VI-C、Table VI、Limitations、Conclusion（7 处） | `ΔRecon=-0.0015` 的方向歧义：代码 delta = conditioned − zeroed = −0.0015，但多处表述为「归零条件使 Recon 变化 −0.0015」（实际归零后 Recon 由 0.1023 升至 0.1039，即 +0.0015） | 统一定义 `ΔRecon ≡ Recon_cond − Recon_zeroed = −0.0015`，并把「归零带来的变化」改为 `+0.0015` |
| C5 | Sec. VI-C「非单调」条 | 「25 dB 塌缩与最低 keep ratio（0.16–0.20 kept coordinates）同时出现」与 CSV 相反：kept_ratio 从 −5 dB 0.161 单调升至 25 dB 0.197；且 0.16 是比例而非坐标数 | 改为「keep ratio 单调上升，故不解释高 SNR 塌缩」，并保留 5→20 步 reverse chain 解释 |
| C6 | Sec. VI-C 消融 (ii) | 「把误差从 range 移到 null slice」，但实测 null MSE 1.97 vs 1.91 几乎不变，range MSE 由 3.44 降至 1.95 | 改为「大幅降低 range MSE、null MSE 基本不变」，并把机理归因于 Prop.2 的 `T_R` 项 |
| C7 | Sec. VI-C「任务响应」 | 称全方法 accuracy `.197–.212`、balanced acc `.16–.24`、F1 `.02–.065`，遗漏 B3（Acc .027 / Bal.Acc .156 / F1 .020）且 Bal.Acc 上限四舍五入有误（.234） | 给出「排除 B3」与「含 B3」两组准确区间 |
| C8 | Sec. II、参考文献全段 | 6 条著录字段硬错：`jscc` 期刊/年份/题名错（应为 IEEE TCCN 2019）、`deepsc` 缺卷页、`uavchan` TR 36.777 标题错、`visdrone` 作者全错、`cddm` 题名与载体错配、`lusurvey` 题名单复数错；`scvae`、`gansc` 在 Crossref/arXiv 查无此文献；`thebibliography{9}` 宽度不足且 17/21 条乱序 | 19 条已核实条目按首次引用顺序重排、补卷期页与 DOI、改 `{99}`；删除 2 条不可核实条目，正文相应位置显式标注 `[\emph{ref.\ to be verified}]` |
| C9 | Sec. III-B、Table I | 称有效 SNR γ「含 allocated power 与 true channel」，但 `channel.py` 中 `eff_snr_db = snr_db + 10log10(power)` 不含真信道；条件向量顺序与代码不一致（代码实现为 `|ĥ−h|` 在 `ν` 前） | 删除「true channel」并给出 γ 的实际表达式；条件向量与表格行顺序对齐代码；`Uses truth now` 改 `yes (via p)` |
| C10 | Sec. VI-C / VI-D | 「Recon 与 PSNR 排序一致」过度陈述（A4 消融存在局部逆序；聚合均值不满足逐点恒等式） | 限定为主表「大体一致」并给出 A4 反例 |

## 二、已修订问题（MAJOR / MINOR / 排版）

- **理论细节**：Prop.1(b) 中 `(1−λ̂)²ε_dc²` 改为 `(1−λ̂)²E[ε_dc²]`（ε_dc 为随机变量）；删除 Sec. V 结尾悬空的「U_s 单调性 heuristic lower-envelope」陈述（全文未定义或证明该单调性）。
- **实现口径**：Sec. IV-B 补 reverse steps 20→5（before compute scaling）还受 `(0.5+0.5c_frac)` 缩放；功率统一为 sweep-mean `4.50/22.28/9.00/7.35` 与 −5 dB `4.50/22.23/9.00/7.30` 两个口径并标「relative power units」。
- **表题与列头**：Table I/III 注明 Utility 无 std；Table I 表题删除表内不存在的 balanced-accuracy 与自引；Table III/V 列序统一为 `Recon. & Utility & PSNR (dB)`；SNR/PSNR 列头补 `(dB)`；Table IV 表题指向 `Appendix~\ref{app:aux}`；裸 `center` 表标注为「not a numbered result table」。
- **交叉引用**：5 处过粗的 `Sec.~\ref{sec:results}`/`sec:theory` 收窄到 `sec:main`/`sec:gapbound`/`app:aux`；硬编码 `Sec.~III-B` 改为 `\ref{sec:channel}`；正文补引 Fig. 1–2。
- **一致性与体例**：英式→美式拼写（generalisation/analyse/normalised 等 25 处）；`noCSI`→`no-CSI`；`Pillar-N`→`Pillar~N`；`Prop.~1`→`Proposition~1`；`$\pm1$`→`$\pm 1$`；精简 Sec. III-D 与 IV-D 约 12 行逐字重复段。
- **排版**：Table II/VI 列宽调整并使用 `>{\raggedright\arraybackslash}p{...}`，编译警告 Underfull \hbox **32 → 14**，0 Overfull \hbox，0 error，0 undefined reference/citation。

## 三、待作者确认（未擅改，逐条报名号）

| 号 | 事项 | 说明 |
|---|---|---|
| A1 | `{scvae}`、`{gansc}` 真实出处 | 联网查无匹配；当前正文已标 `[ref. to be verified]`。投稿前须补原始文献，否则应删除 B2/B3 对应引文或重述基线来源 |
| A2 | `{cddm}` 版本取舍 | 现按正文「GLOBECOM 2023」取会议版（题名 `...for wireless communications`，pp. 7429–7434）；若本意引期刊版，须整体替换为 IEEE TWC 2024 |
| A3 | 功率与单位口径 | `P_max=27` 标 dBm 但代码未做 dBm→W 转换；`m_bits`、`σ²_0`、`g_t`、`energy units` 未给数值；`N_scΔf=960 kHz` 与 `B_max=10 MHz` 关系未交代 |
| A4 | 作者信息 | `wangqinmin@gdust.edu.cn` 与 `ziyonghui@gdsu.edu.cn` 域名不一致；Yonghui Zi 无 ORCID；Zixin Wang / Yonghui Zi 传记缺学位信息；`\section*{Author Biographies}` 未用 IEEEtran `IEEEbiography` 环境 |
| A5 | 两处小数位 | Table I B8 Recon `.126` vs E12 CSV 均值 `.125`；Table III A5 Utility `.188` vs CSV `.187`；建议作者确认是否订正 |
| A6 | Table VI 重复证据 | B4 与 condition-zeroed 探针为同一配置，已精简重复表述；若需保留两项独立证据须补新实验 |
| A7 | 代理量量纲 | `\hat T_R=2\hatκ²σ²` 与 `T_R=2L_R²rσ²` 的 `r` 因子一致性需作者确认 `\hatκ` 是否已含 r 维度 |
| A8 | 方程标签 | 34 个编号方程中仅 14 个有 `\label`；不影响编译，但如正文需交叉引用应补签 |

## 四、收口与自检

- 已核对 96 项格式一致性 + 21 条引文 + 11 方法 × 3 seed E12 CSV + 源码指标定义
- 还缺 8 项待补（A1–A8，逐条报名号）
- 下一步只做：补齐 `{scvae}`/`{gansc}` 真实出处并确认 A2–A5，然后重编译定稿

**自检：12/12**（字段齐 / 格式对 / 0 编译错误 / 0 未定义引用 / 0 Overfull / 无承诺用语 / 无编造条目 / 无越界操作 / 数值逐项回查 CSV / 引用按首次出现重排 / 假设已显式标注 / 待确认项已单列）

✅ 本阶段已交付：全面体检报告 + 修订稿 `main_revised.tex` / `main_revised.pdf`（19 条已核实文献、理论/数值/排版修订）
📍 下次回来建议：补齐两条待核实文献出处 + 确认 P_max 与 B8/A5 小数位，再做投稿前终检
🎒 下次请带：B2/B3 原始文献 PDF 或 DOI、目标期刊最新 author guidelines、P_max 功率换算口径说明

> 变更记录（G08）：本轮改动依据 C-100—C-600 一致性判据、C-501—C-504 引文判据、E12 held-out CSV 与 `metrics.py`/`channel.py` 源码；未解决项见 A1–A8。本输出为辅助材料，不替代导师、作者与期刊编辑的专业判断。
