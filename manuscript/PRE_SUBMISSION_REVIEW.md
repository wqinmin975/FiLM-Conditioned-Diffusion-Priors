# FALCON 投稿前预审 · 核对与分级处置备忘

日期：2026-12-26。基准稿件：`main.tex`（7 页，编译 0 错/0 未定义）。
核对方式：逐条对照现稿文字、`results/E1|E2` 聚合 CSV、源码 `lawn_semantic/`。
标注：**属实** = 稿件/代码/CSV 可证；**部分** = 方向对但措辞需校准；**待核** = 需联网或跑批后确认。

## 总体判断
同意预审结论：当前稿本质是工程进展报告，4 条 CRITICAL 均属实。核心主张（分配器增益、条件先验增益、多模态融合）目前都缺可站得住的证据。在 held-out 重训 + 多种子显著性跑完之前，不应按正式期刊/会议投稿；现有诚实标注值得肯定，但不能替代结果。

---

## A. CRITICAL（不解决不应投）

### C1 全部数字为训练分片结果，自陈存在划分 bug —— **属实**
- 证据：`main.tex` Sec VI-A 已写明表内数字为 split-shadowing 修复前的 training-split、undertrained 值；Abstract/Conclusion 已限定未在 held-out 确认。
- 核对：`E1/*_agg.csv`、`E2/*_agg.csv` 确为划分修复前跑批；本机无新的 disjoint-test 评测产物。
- 处置：**阻塞于跑批**。投稿前必须按固定种子 70/15/15 重训，在 disjoint test 子集复现表 I/II/III 并替换；5–10 seed + 校正后显著性是投稿前置，不能留在 Future Work。
- 未跑批前：摘要、表题、结论中所有性能对比必须保留 "training-split, not a generalization estimate" 标注。

### C2 分配器为孤儿贡献，消融显示移除它结果不变 —— **属实**
- 证据（CSV 实测均值）：
  - 表 I：B6 Greedy / B7 DRL-only / B8 MPC-only / Ours recon 均 **.588**，PSNR **−6.98~−6.99**，utility **.312~.313**，三位小数相同。
  - 表 III：A2 noMPC **.588 / −6.99 / .312**，与 Ours **.588 / −6.99 / .312** 逐值相同。
- 核对：分配器前向接线在代码侧已落地（p→eff SNR、b→rate/top-k、c→reverse 步数），但重建/约束指标上无可观测差异。
- 处置（二选一，需拍板）：
  - (a) 补 held-out 对比：B6/B7/B8/Ours 在**约束满足率、电池耗尽率、时延违规率、能量与 CPU 开销**上的差异 + 校正后 p 值；指标不能只看重建质量。
  - (b) 实验暂不具备条件：把摘要/贡献/结论中的 "two-timescale allocator" 由**贡献降级为框架组件**，明确不主张分配器经验优势。

### C3 核心机制（条件先验填 null 子空间）未隔离验证，且重建劣于零预测 —— **属实**
- 证据：表 II 全 sweep PSNR **−8.59 ~ −6.47 dB**（负）；表 I B5/Ours −6.99、B4 −8.61。按 Sec VI-D 定义，负 PSNR 意味 MSE 超过信号方差。
- 核对代码：**无 zero-fill 零填充基线**；range/null MMD 仅有分解，缺 zero-fill / unconditional prior / conditioned prior 三方案在同一 null 子空间 MSE 上的对照；最好/最差样例尚未在稿件出现。
- 处置：**部分阻塞**。
  - 补 null-subspace MSE 三方案对照表（zero-fill / 无条件 / 条件），按 SNR 报告。
  - held-out 复核负 PSNR 是否持续；若仍劣于零预测，先排查训练目标、latent 归一化、噪声调度、reverse 步数，再谈投稿。
  - 重建样例 + 失败案例分析由 Sec VII-3 **前置到投稿前**。

### C4 稿件形态是进展报告，Sec VII 整节列未完成验证 —— **属实**
- 证据：Sec VII 四条均为 "Remaining: ..."；正文多处 preliminary/undertrained/not yet validated。
- 处置（路径二选一）：
  - 路径 A（期刊/正式会议）：Sec VII 所列实验全部完成后再投。
  - 路径 B（workshop/短文）：未完成项压缩为 Conclusion 后 Future Work 一段；删除 "wiring is in place / remaining" 类工程状态描述；所有已报数字先在 held-out 复现。

---

## B. MAJOR（一审会被点）

### M1 相关工作缺最接近的 null-space / 扩散语义通信工作 —— **属实（文献待核）**
- 核对：现稿仅 9 条 `\bibitem`，无扩散/逆问题语义通信对照，无领域综述锚定。
- 处置：Sec II 增 "Generative / diffusion semantic communication" 段，按差异轴（作用子空间 全/range/null、条件输入 CSI/文本/无、接收器 one-shot/迭代扩散）逐篇对齐。
- **注意**：预审列出的 SING、COMMIN、CDDM、Latent Diffusion、Grassucci、COMST 综述等，**投稿前须逐条核验 arXiv 编号、作者、标题、年份与出处**，不得凭清单盲引；核验通过再补卷期页码。

### M2 基线定义含糊，基线间未等化 —— **属实**
- 核对：`baselines.py` 中 `B5_FALCON` 与 `Ours` 同为 `_flags("ours")`，是**重复标签**，结构上无差别；表 I 二者数字逐列相同与此一致。
- 处置：写清每个基线的结构、参数量、训练轮次、reverse 步数、条件输入；补参数/GFLOPs/前向时延/能量对比；所有基线与 Ours 同等轮次、同等步数后再比。参数审计与时延测量代码已就绪，等化表待跑批。

### M3 理论：符号冲突 / 界强度 / 假设 / 条件位置 / oracle 量 / 权重 —— **部分属实**
- **符号冲突（属实）**：`P_R` 既作正交投影矩阵（Eq 链式、Sec V-B），又作总输入功率（容量界 Eq）。功率应改为 `P_{\rm tot}` 或 `P_{\rm in}`。
- **容量界强度（属实）**：把 rank-r MIMO 容量直接当上界作用于源互信息 `I(X;Z_R)`，量纲/命题强度偏强；应改写为"高斯输入近似下的松上界，非精确容量"。
- **A4 过强（属实）**："条件先验最小化到经验条件的 KL" 近似等价先验最优，条件化增益近平凡推论；应弱化 A4 下的 proposition 措辞为启发式，或补 KL/MMD 随训练下降的证据。
- **Prop 1 条件位置（属实）**：非正交 `A†` 修正放在命题后半段正文，应把"行标准正交"条件写进命题标题与首句。
- **oracle 量混入条件向量（属实）**：Eq(3) 的 `‖ĥ−h‖` 是 oracle 量；应拆 trained-context（含该 oracle 仅用于评估记账）与 deployed condition（仅 ĥ）两组，避免误以为使用真实 CSI。
- **α/β 与主导项不符（属实）**：Eq(4) α=0.7 加权任务项，但任务项近似常数、分数由 β=0.3 重建项主导；需说明权重取值理由或调整权重。

### M4 场景规模数字前后不一致，单位口径未交代 —— **属实**
- `B=64` 批量与 `4×3=12` 链路的关系未交代（批量维？）；telemetry/timeseries 术语不统一（集合用 timeseries，正文用 telemetry）。
- 速率 `R=b·log₂(1+γ)` 与 B_max=10 MHz、64-FFT、15 kHz 子载波间隔的换算未写清；`P_max=27 dBm` 到线性功率只一句 "converted to linear"，缺 dBm→线性换算式。

### M5 多模态在未配对数据上训练，各模态贡献未验证 —— **属实**
- 核对：`data.py` 已携带 text/telemetry 标签但评测未用，**无逐模态指标**；表 III A7 missText 与 Ours 相同（.588/−6.99/.312），文本分支当前无可观测贡献。
- 处置：配对后重训并给逐模态贡献；暂不具备条件则把首条贡献降级为 "image-centric encoder with text/telemetry branches"，不主张三模态融合增益。

### M6 两个重建指标排序相反，未选定主张指标 —— **属实**
- 核对：B1/B2 PSNR 正（2.46~2.48 dB）但 recon 低于扩散接收器；正文以 recon/utility 为主轴，未解释 PSNR 反常。
- 处置：明确主张以哪个重建指标为准并在该指标下完成全基线对比；解释另一指标反常（高能量子空间主导 PSNR）。

### M7 统计协议写入正文但未执行，表内无显著性标记 —— **属实**
- 核对：Sec VI-D 协议段描述配对 t / Mann-Whitney U / Holm 校正，但同段写明数字 predated them、无显著性带；表 I/III 无 p 值。
- 处置：投稿前所有对比带校正后 p 值/标记；否则把协议段移附录或删除，避免过度声明。

---

## C. MINOR（清单）
- 表 III 删 A6 rewardWeight† 无效行（自注 "not a valid ablation point"），或移脚注。
- 图 1/2 曲线拥挤（B4–B8/Ours 近乎重叠）：分接收器基线组、分配器消融组绘图；补 seed 阴影带；色盲友好配色 + 形状标记；图题脱离正文可读。
- 表 I 标题 "three seeds" 但表内无 std：补 std 列，或注明 std 见表 II。
- 参考文献：[1][2] 补卷期页码；[3][4] 补会议页码；[5] DDPM 作者/年份核对；[8] 3GPP 标题年份核对；补 M1 文献。
- 文字：`consistent with—but not proving—` 改 `consistent with, but does not prove,`；PPO 12 维状态超长句拆分；冠词/主谓/时态通读。
- 术语：telemetry/timeseries 统一；range/null 子空间首次出现给定义（Sec IV-B 已有，可在 Sec III-C 预告）。
- 分辨率局限：32×32×3 小目标丢失，在局限性段明确对分类/检测结果的影响。
- 方程引用：逐式核对约束 (5)–(9)、(10)–(21) 是否正文均引用；`q∈{0,1}`、K_max=16、r=16、d=32 关系需文字说明。

## D. 额外核查发现（预审未点到）
- **PSNR 口径稿件与代码不一致**：稿件 Sec VI-D 定义 PSNR=`10log10(‖z‖²/(d·MSE))`（归一到信号方差）；但 `metrics.psnr()` 实际按 `max_val=1` 的**绝对 MSE** 计算，未除信号能量。这是 recon 与 PSNR 排序相反的部分原因。需二选一：修 `psnr()` 归一到信号方差，或改正稿定义。
- **recon 与 PSNR 同源 MSE 但归一化分母不同**：`reconstruction_quality` 分母 `mean(z²)`，`psnr` 分母 1；两指标不可直接互证，投稿前须统一口径并在 Measurement 小节写明。

## E. 分类汇总

### 现在可改（不依赖新跑批，纯稿件/定义/口径）
1. 功率符号 `P_R → P_tot`，消除与投影矩阵冲突（M3）。
2. 条件向量拆 trained / deployed 两组（M3）。
3. 术语统一；补 B=64 与 12 链路关系；补 dBm→线性、速率-子载波换算式（M4）。
4. 容量界改松上界措辞；Prop 1 条件入标题；A4 弱化；说明 α/β（M3）。
5. 删 A6 行；表 I 补 std 或注明；M7 协议段标注待执行或移附录（M7/MINOR）。
6. 修/对齐 PSNR 口径（D）。
7. 贡献降级措辞（C2b/M5b，需拍板）。

### 阻塞于 held-out 跑批（本机 CPU/1.6GB 无法完成）
- C1 全表 held-out 替换 + 5–10 seed + Holm 显著性。
- C3 zero-fill 三方案 null-MSE 表、负 PSNR 复核、样例/失败案例。
- M2 等化基线表（参数/轮次/步数/能量/CPU）。
- M5 配对数据 + 逐模态指标。
- M6 选定指标下的完整对比。

## F. 决策记录（2026-12-26 拍板）
1. **三模态融合：保留为待验证贡献**（不降级为框架组件）。
   - 含义：贡献第 1 条保留，但措辞维持"pending-validated"，当前不得主张三模态融合增益；A7 missText 与 Ours 相同、文本/遥测标签未配对，保留该贡献的前置条件是阻塞跑批完成**标签配对 + 逐模态（image/text/telemetry）指标**。
2. **目标体裁：期刊长文**（不走 workshop/短文降级路线）。
   - 含义：G/K 之外的全部阻塞项（C1 held-out 重训替换、C3 zero-fill 三方案与样例失败案例、M2 基线等化、M5 逐模态、M6 指标选定全对比、分配器约束层指标）**投稿前必须跑完**；Sec VII 不能以工程状态留在正文，须转为正式实验或集中 Limitations。
3. 分配器（MPC–PPO）去留：与三模态同属第 1 项捆绑问题，用户本轮只点名三模态，**分配器待单独确认**。期刊长文路线下默认按"保留为待验证贡献"处理，前置条件是补约束满足率/violation/能耗/队列/时延/开销 + 校正后显著性；若跑批仍无差异再降级。
4. M1 所列 arXiv 扩散/null-space 文献是否联网核验元数据后补相关工作：**待确认**（不盲引）。

---

# 第二版评审（P0/P1/理论修正）逐条核对 · 2026-12-26

核对基准：`main.tex` 现状 + 源码 `channel.py / env.py / diffusion_cond.py / snr_adapt.py` + 已装环境版本。
标注：**属实** = 稿/码可证；**部分** = 方向对但现稿已部分收敛；**陈旧** = 对现稿不成立；**代码矛盾** = 稿与码口径不一致。

## G. P0（必须修改）核对

### G1. 数据划分与结果声称 —— **属实（同 C1）**
现稿 Sec VI-A 已自陈 training-split/undertrained；主表仍须 held-out 重训替换。阻断跑批。一致。

### G2. 任务定义与 U_s 矛盾 —— **部分属实**
- 现稿已部分收敛：Eq(4) 后文字（163–169）写明任务头未收敛、U_task 近似常数、分数主要由重建项驱动；结论（580–584）已声明 utility 是重建趋势、非任务优越性。
- 残留矛盾：Eq(4) 仍是 α=0.7 加权任务项 / β=0.3 重建项；标题与摘要仍用 "semantic transmission"。
- 评审要求二选一：(a) U_s 改重建为主、任务项降 appendix/future；或 (b) 明确写 "α=0.7 仅用于训练稳定性，评估结论不依赖任务项"。
- VisDrone 已标注为 image-level dominant-class classification（427–431），不是检测——这条已到位；但表内未列 majority/random 基线行（见 G7）。

### G3. 分配器贡献降级 —— **属实（同 C2）**
贡献第 3 条（86–88）已标 "empirical advantage not yet established"，但仍在贡献列表；结果节 585–586 已声明无可观测差异。处置同 C2：补约束层指标，或降级为框架组件。

### G4. 条件向量 oracle 项 —— **属实，且为代码矛盾（比现稿措辞更严重）**
- 稿（147–155）：称 `‖ĥ−h‖` 是 oracle、"used only in evaluation"，部署只用 ĥ。
- 码：`env.py:445` 用真值 h 算 `csi_err = ĥ−h`；`channel.py:93` `err = csi_error.abs()` 进入条件向量；`env.py:448` 把该向量喂给**训练中的接收器**。即训练条件实际含一个部署不可得的 oracle 量，与稿件"仅评估用"表述不符。
- 维度计数：稿件写 "eight entries"；`condition_vector` 实际 **dim 7**：`[|ĥ|, SNR, σ², onehot(3), |csi_err|, Doppler]`。
- 条件 dropout：稿件 144 称 "a condition dropout is applied in training"；码中无训练期随机掩码——`drop_csi` 只是 B4/A1 无条件基线标志，`eval_drop_csi`（env.py:62,449–450）仅推理期置零；配置文件无 dropout 比例。属过度声明。
- 修法（评审 P0-4）：拆 `c_deploy`（7 维，不含 oracle）与 `c_eval`（含 oracle，仅诊断）；训练若用 oracle 必须补"去 oracle"消融，否则删除该维；写明 dropout 是否启用及比例。**纯稿件可先把条件向量拆成两组并更正维度；oracle 入训练的消融阻塞跑批。**

### G5. 理论量纲与假设 —— **属实，逐条见 H 节。**

## H. 理论部分逐条核对

### H1. 必要信息条件 I0 循环定义 —— **部分属实**
现稿 292–303 已写 "does not derive an explicit lower envelope on R(D)"；评审建议把 I0 改为"达到目标失真/任务阈值所需最小互信息阈值"，消除 `I0=I(X;X̃)` 的循环感。可纯稿改。

### H2. 容量上界符号冲突 + 强度 —— **属实（同 M3）**
`P_R` 同时是投影（234）与总输入功率（315）；317–320 已注明 Gaussian 近似、非精确容量。功率符号须改 `P_tx`/`P_in`。可纯稿改。

### H3. Prop 1 条件位置 —— **属实（同 M3）**
A2 行标准正交条件在假设节；命题标题/首句应写明，非正交 `A†` 形式保留。可纯稿改。

### H4. Prop 2 量纲 + Lipschitz/收缩矛盾 —— **属实，两处硬伤**
- 量纲：`ε_prior` 定义为 TV/MMD（无量纲概率距离，[0,1]），Eq(18) 却直接与 κ‖η_R‖（latent ℓ2 范数）相加，量纲不一致（347–359）。修法：改用 W2 或定义为条件均值偏差+波动（欧氏尺度）；或明示"TV 为无量纲先验不匹配指标，式(18) 是示意分解，非严格欧氏界"，不要与范数直接相加。
- 矛盾：354–356 写 "Lipschitz (i.e. a bounded non-expansive contraction). Setting κ=L≥1"。contraction 要求 L<1，非扩张 L≤1，却又取 ≥1。须删除 "bounded non-expansive contraction" 与 "≥1" 冲突：L 为有限 Lipschitz 常数，若进一步假设非扩张则 L≤1；κ 不默认 ≥1。
- 可纯稿改措辞；欧氏尺度化的严格界需重推。

### H5. Prop 3 交叉项 —— **部分属实**
377–382 已保留"不假设独立"并给 Cauchy–Schwarz；评审建议补 `E‖η_R‖²=rσ²` 的推导条件（A2–A3 已引，可显式化）。

### H6. A4 / A5 条件收益假设 —— **属实**
- A4（283–285）：DDPM noise-prediction MSE 训练目标不保证"最小化到经验条件的 KL"；应写成额外假设或经验观察，不能由训练目标推出。
- A5（286–289）：c 含 SNR/信道/类型，可能与 Z_R 相关，条件独立脆弱；应弱化为"给定 Z_R 后 c 残余依赖可忽略"，或删除条件熵 `H(Z_N|Z_R,c)≤H(Z_N|Z_R)` 直接推 mismatch 更小的句子（402–405 已部分免责，建议直接删该句）。

### H7. 符号复用 —— **属实**
`γ` 三处复用：SNR（Eq 2，140）、FiLM 增益（239）、噪声水平 κ(γ)（356）。建议 FiLM 改 `γ_f, β_f`，SNR 保留 γ，噪声水平另记 `ℓ` 或 `ρ`。可纯稿改。

### H8. 软件版本 —— **核实：非笔误**
本机实装 torch **2.14.1+cpu**、torchvision 0.29.1+cpu、numpy 2.5.2、scipy 1.18.1，与稿件 417–418 一致；版本真实，无需改。

## I. 实验补充清单（P1）核对

| 评审要求 | 现稿状态 | 处置 |
|---|---|---|
| held-out 主表 3 seed mean±std + paired test | 协议已写（617–631），数字 predated | 阻塞跑批 |
| 公平基线：同参数/同轮次/同步数/同预算 | 参数审计已做；轮次/步数/能量未等化（610–615） | 阻塞跑批；补"conditioned/no-consistency"、"consistency/no-conditioning" 消融 |
| 固定 reverse 步数消融 + 各 SNR latency/FLOPs | A5 fixedSteps 行存在；无 per-SNR latency；自适应步数 20→5（snr_adapt.py:10）且 compute_frac 再缩放步数（diffusion_cond.py:124），存在计算预算差 | 阻塞跑批；可先在 setup 写明步数随 SNR/compute 变化 |
| 分配器约束满足率/violation/能耗/队列/时延/reward | 代码有 reporting 位，未出表 | 阻塞跑批 |
| 任务指标：balanced acc/macro-F1/per-class recall/confusion/majority | 已在诊断 JSON（444–448）；表 I 仅 Acc/BalAcc/F1；majority 0.671 仅散文（470–477）未成基线行 | 表行补全阻塞跑批；B3 .050/.068 近随机，需 majority/random 对照 |
| 重建指标：range/null MSE、latent MSE/PSNR、MMD、latency | range/null MSE、MMD、κ 代理已 emit；图像 PSNR/SSIM/LPIPS 缺（当前仅 latent） | 阻塞跑批 |
| 多模态消融 image/text/ts-only、gate on/off、top-k | A7 missText 存在；逐模态缺失 | 阻塞跑批 |
| 条件向量消融：去 oracle/Doppler/onehot、dropout 比例 | 无 | 阻塞跑批 |
| 计算开销：参数/FLOPs/CPU 时间/平均反向步数 | 参数/时延已测；总 CPU 时间、平均步数待补 | 阻塞跑批 |

## J. 写作/格式核对
- **相关工作无引用标记**：Sec II（98–118）整段无 `\cite`，仅方法名；须补引用并内联标注。属实。
- **摘要标签**：现稿用 "Problem. Method. Theory. Results. Scope." 结构化标签；正式期刊建议改连贯段落（workshop 可保留结构化）。
- **条件向量编号**：拆 deploy/eval 后须重新计数编号；Eq(3) 8 项与 onehot 计数须一致。
- **表 II**：评审称"正文未给表"——**陈旧**，现稿 `tab:snr`（520–540）已是表 II。
- **图**：缺系统框图、扩散流程、MPC/PPO 两时间尺度图；现有两曲线拥挤、无 seed 带。
- **限制节**：32×32、CPU-only、训练 split、任务头未收敛、分配器未验证、无 held-out 结论——需集中成 Limitations 段。
- **代码/数据可用性声明**：缺。

## K. 第二版新增：现在可改（纯稿/定义，不依赖跑批）

### K-done（2026-12-26 已落地；main.tex 编译 7 页 0 错，41 测试通过）
- G4：条件向量拆 `c_dep`（|ĥ|,γ,σ²,onehot,ν）+ 诊断 oracle `‖ĥ−h‖`；诚实标注当前训练条件仍含 oracle、去 oracle 变体为待做消融；删除"训练期 dropout"表述；代码 `channel.py` docstring 维度更正为 8 并加 oracle 注释。
- H4：ε_prior 标为无量纲 TV/MMD 代理、不与欧氏范数直接相加；Prop2/3 改用欧氏 `e_mean`；Lipschitz 为 `L<∞`，非扩张仅 `L≤1` 附加条件，删 `≥1` 与 contraction 混用。
- H7 FiLM `γ_f/β_f`；H2 功率 `P_R→P_tx`（投影保留）；H6 A4/A5 弱化、条件熵直推句改免责、删 "minimizes KL"。
- G2：注明 α=0.7 任务权重仅为训练稳定，结论不依赖 U_task。

### K-remaining
- H1 I0 阈值化改写；H5 显式 `rσ²` 推导条件；H3 Prop1 条件入标题。
- J：Sec II `\cite`（待 M1 联网核验，不盲引）；摘要标签；集中 Limitations 段；代码/数据可用性声明。
- 表 I majority/random 基线行占位（数字待跑批）；系统框图/扩散流程/MPC-PPO 图、seed 带。

### 原始清单
1. G4 条件向量拆 `c_deploy/c_eval`，更正为 dim 7，删去"训练期 dropout"表述（或注明当前未启用）。
2. H4 量纲：ε_prior 与范数不直接相加，标注示意分解；Lipschitz/收缩矛盾删 `≥1` 与 "non-expansive contraction" 混用。
3. H7 FiLM 符号 `γ_f/β_f`；H2 功率 `P_R→P_tx`；H3 Prop1 条件入标题；H6 A4/A5 弱化措辞、删条件熵直推句。
4. G2 二选一：U_s 权重说明改为"α=0.7 仅训练稳定、结论不依赖任务项"，或降重建为主。
5. H1 I0 阈值化改写；H5 显式 `rσ²` 条件。
6. J：Sec II 补 `\cite` 占位（待 M1 文献核验后填）、摘要标签、限制段、可用性声明。
7. 表 I 补 majority/random 基线行占位（数字待跑批）。

---

# 第三版评审（P0/P1）逐条核对 · 2026-12-26

核对基准：`main.tex` + `env.py / channel.py / drl_inner.py / metrics.py` + E1 CSV + 实用图。
判定：**属实** / **部分** / **陈旧** / **代码矛盾**。

## L. P0 硬伤

### L1. 任务头在发射端编码器 latent，任务指标不是语义传输指标 —— **属实（代码确认）**
- 代码：`env.py:461` `logits = self.head(z)`，z 是编码器 latent；接收器估计 z_hat 只用于重建。`env.py:470-472` `utility=α·accuracy+β·recon`；`env.py:486` 分配器 reward 直接用该 utility。
- 证据：表 II Acc 恒 .194、Bal.Acc .675–.676、F1 .185–.188 跨 SNR 不变，正是任务头不经信道的直接表现。
- 后果（评审成立）：① 表 I/II 的 Acc/Bal.Acc/F1 不能作为语义传输性能；② U_task 不是接收端任务效用；③ 式(11) reward 里 α=0.7 骑在发射端常数上，reward 语义不成立；④ "task-oriented left as future work" 与主表仍报任务指标矛盾。
- 处置（二选一，战略决策）：(a) 任务头移到接收端 z_hat/解码 x̃ 重训；(b) 删除任务指标与 U_task，全文纯 reconstruction-oriented。期刊长文 + 已定位重构框架 → 倾向 (b)：任务列改名 "encoder-side auxiliary classification (not through channel)" 并移附录，主表只留重建指标；式(11) reward 改用 U_recon 或接收端任务效用。**待拍板。**

### L2. 训练条件除 oracle 误差外还含半真值量 —— **属实（代码确认，比已记录更宽）**
- 已记录：`|csi_err|=|ĥ−h|` 用真值 h（`channel.py:93`，`env.py:445`）。
- 新核实：可部署向量里其余分量也非纯接收端可得——
  - `onehot(type)`：信道类型由 env 按真值/压力周期指定（`env.py:411-415`），非接收端估计；
  - `γ=eff_snr` 含分配功率 p_frac（`env.py:423`），接收端是否已知 p 未定义；
  - Doppler `ν` 当前默认 0.0（`channel.py` 默认参数），未估计。
- 处置：逐条标注哪些可由接收端测量/估计、哪些是真值/分配侧；主结果必须用 deploy-conditioned（去 oracle）重跑，oracle 结果降附录；补 oracle vs deploy 消融，增益消失须如实报告。**阻塞跑批。**

### L3. B6/B7/B8/Ours 三位小数完全相同 —— **属实（CSV 确认）**
- E1 CSV：B6/B7/B8/Ours recon 均 .588、PSNR −6.98~−6.99、utility .312~.313；B5 除 Bal.Acc .676 外相同。这不是 "numerically close"，是当前日志 identical。
- 现稿 585–586 写 "numerically close; no advantage evidenced"，应改为 "identical in current logs, indicating an implementation/evaluation issue"，不得据此写分配器无效。
- 待查：各方法 p/b/f/k/q 统计、约束满足率、violation、队列、能耗、时延、reward；若分配器未接入重建评估，删除 B6–B8 与分配器对比，只保留 skeleton 描述。
- 附加：B5 与 Ours 需在组件矩阵（encoder / condition / range consistency / allocator / multimodal）中区分；若 Ours=B5+allocator 且 allocator 无效，则 Ours 相对 B5 无增量。

### L4. 图与表一致性 —— **部分属实：CSV 一致，PNG 存在绘图映射问题**
- CSV：Ours utility 0.260→0.328，B5 0.260→0.328，二者相同；与表 I Utility .312 一致。
- 但 `semantic_utility_vs_snr.png` 中低平紫色 B5 系列（~0.11）与其 CSV（0.328）不符，存在绘图序列/图例/颜色映射错误。评审所称 "Fig.2 Ours 0.10–0.12" 系把 B5 紫色系列误归 Ours；**方向成立（图表必须逐 SNR 核对），具体归属需重绘图例后再定。**
- 处置：重绘 Fig.1/2，逐点对齐表 II；加 shaded std/95% CI（Recon std ~.10、PSNR std .54）；图注标 training-split diagnostic。**阻塞跑批后出图。**

### L5. Recon 与 PSNR 定义/尺度不自洽 —— **属实（代码确认）**
- `metrics.psnr()`：`10log10(max_val²/MSE)`，max_val=1，**未除信号方差**；`reconstruction_quality()`：`1−MSE/mean(z²)`。两者 MSE 同取 z_hat/z，但归一化分母不同。
- 自洽性核对：若 latent 经 LayerNorm 到零均值单位方差（mean z²≈1），recon .588 → MSE≈.412 → 按方差归一 PSNR ≈ +3.9 dB，而报告 −6.99 dB；数值无法自洽，说明 z_hat 尺度与 z 不在同一已声明尺度，或两指标在不同张量/归一化下计算。
- 处置：统一在同一 latent/图像空间、同一归一化下重算；表列名改 "Recon quality 1−D" 与 "Latent PSNR (dB)"；解释 B1/B2（正 PSNR、低 recon）与 FALCON（负 PSNR、高 recon）为何反向；无法对齐则删其一主指标。**阻塞跑批 + 口径对齐。**

### L6. 缺 range/null MSE，扩散核心贡献未隔离 —— **属实（同 C3）**
- 诊断 JSON 已 emit range_mse/null_mse/prior_mmd/kappa，但主表 I/II 未列；无法证明条件先验恢复 null 子空间。需主表加 range/null MSE、条件 vs 无条件 null MSE、MMD、固定步数 vs 自适应步数消融、每样本 latency/FLOPs。**阻塞跑批。**

## M. 理论部分核对

### M1. A1 条件目标应为 Z̃_R 而非真 Z_R —— **属实（新）**
- 现稿 A1：接收端 `Z̃=Z_R+Z̃_N`，先验 `p_θ(z_N|Z_R,c)`。接收端没有真 Z_R，只有观测 Y_R 或 Z̃_R=A^T Y_R。
- 修正：`Z̃=Z̃_R+Z̃_N`，`Z̃_N∼p_θ(z_N|Z̃_R,c)`；理论中 Z_R 标为理想 range latent，接收端用 Z̃_R 近似；条件收益分析在 Z̃_R 条件下重写。**纯稿可改。**

### M2. Prop 2/3 缺样本波动项，Z_N* 未定义 —— **属实（部分已改）**
- 本轮已把欧氏均值偏差记为 e_mean，但未含先验采样波动 σ_θ² 与数据条件波动 σ_data²；`Z_N*` 未定义（真实样本还是条件均值）。
- 修正：定义 e_mean 为 `‖E_{pθ}[Z_N|Z̃_R,c]−E_{pdata}[Z_N|Z_R]‖`，总 MSE 界补 σ_θ²+σ_data² 项；否则 Prop 3 不完整。**纯稿 + 推导。**

### M3. TV 代理收益 ≠ 欧氏 MSE 收益 —— **属实（新，需显式免责）**
- 式(20)-(21) 只证 TV/MMD 代理 ε_prior 减小；Prop 3 总 MSE 用 e_mean。两者之间无严格推出关系。
- 需写明："conditioning benefit is proved only for the TV/MMD proxy ε_prior, not for the Euclidean null MSE e_mean or total MSE; a KL/TV→e_mean bound needs additional moment assumptions and is not claimed." 不要把式(21) 放在 Prop 3 后暗示总 MSE 收益已证。**纯稿可改。**

### M4. A4 与当前训练目标不匹配 —— **属实（同前，已部分落地）**
- 已注明非 DDPM 目标直接结论；仍需在摘要/理论节写明 "conditioning benefit is a proposition under an additional KL assumption the current trained model does not satisfy; it is not an empirical claim for FALCON"，条件增益完全降为待 deploy 重训的经验诊断。

### M5. A5 建议删除或量化 —— **属实（部分已弱化）**
- c 含 γ，γ 含 p，p 可能依赖 saliency/语义，c 可能携带 X 信息。现稿已弱化为残余依赖可忽略；建议要么删除 A5，要么改为可检验假设 `c⊥X|Z_R`（c 由信道状态独立生成、不由语义分配决定），并注明不满足时上界需加 I(X;c) 项。**纯稿可改。**

### M6. 符号与容量界
- **γ 复用（剩余）**：FiLM 已改 γ_f/β_f，但 κ(γ)、L(γ) 的扩散噪声水平仍与 SNR γ 同符号。建议 SNR 记 γ_snr，噪声水平记 τ 或 ℓ。**纯稿可改。**
- **容量界缺 |h|²（属实，新）**：式(14) `r log2(1+P_tx/(rσ²))` 未含信道增益；应 `r log2(1+P_tx|h|²/(rσ²))` 或对 h 取平均；并强调 Z_R 非高斯，仅 approximate Gaussian envelope。**纯稿可改。**
- **k/K_max/r/q 关系不清（属实，新）**：K_max=16 retained、r=16 range rank、d=32；若 k<16 如何选 rank-16 range？需约束 r≤k 或 r=min(k,16)；明确 saliency soft mask 与 allocator 离散 q 是同一 mask 还是两级；P_R 是固定正交投影还是数据依赖投影——若数据依赖，固定 P_R 的 orthogonality 界不适用。**纯稿可改。**
- **速率可行性约束缺失（属实，新）**：式(6)-(9) 未把 k/r 与可达速率 R、时延 T、QPSK/OFDM 符号数联系；缺 `r≤min{k, ⌊R·T·m_bits⌋}` 类约束；容量界与分配变量 p/b 未进同一约束。**纯稿/模型补全。**

### M7. PPO 动作维度 —— **部分属实（评审 384 维猜测不准确）**
- 代码：离散 mask 头 `n_feat=latent_dim=32` Bernoulli（`drl_inner.py:34,56,64`），连续动作 3 维；mask 是全局 latent 维掩码，**非** 4×3×32=384 维。评审 384 维不成立，但现稿未讲清 12 维全局状态如何出 32 维 mask，需补动作空间定义与归一化。**纯稿可澄清。**

## N. 第三版与前两版重叠项（不再重复展开）
held-out 主表 + 多种显著性、majority/random 基线、B5 vs Ours 组件矩阵、公平计算预算/固定步数消融、条件消融（oracle/zeroing/去 Doppler/onehot/γ）、扩散消融（range consistency、hard/soft、guard、FiLM、步数）、多模态消融、训练稳定性（更多 episodes/LR schedule/EMA/early stopping/grad clip）、参考文献/符号表/可用性声明/限制节、术语 "semantic utility"→"reconstruction utility"。

---

# 第四版评审（C1–C4 / M1–M7 / MINOR）逐条核对 · 2026-12-26

核对基准：`main.tex` + 源码/CSV + 联网核验六篇 arXiv 元数据。

## CRITICAL
- **C1 训练分片数字、划分 bug**：属实，**阻塞**（本机算力无法 held-out 重训）。摘要/表题/结论/局限均已标注 training-split、非泛化估计；闭环动作只能是重训替换数字。
- **C2 分配器孤儿贡献**：属实，**待拍板**。(a) held-out 资源层指标 + 校正 p 值——阻塞；(b) 从贡献降级为框架组件、明确不主张经验优势——纯稿可改。
- **C3 核心机制未隔离、PSNR 为负劣于零预测**：属实，**阻塞**。缺 zero-fill / unconditional prior / conditioned prior 的 null-MSE 对比表；负 PSNR 说明 MSE>信号方差。现稿已如实写出，隔离基线与重训排查阻塞。
- **C4 工程进展报告形态**：**待拍板分支**。期刊路线须先跑完 Sec VII；workshop 路线把 Sec VII 压成 Future Work 一段、删工程态描述。

## MAJOR
- **M1 缺 null-space/扩散语义通信与综述**：**已落纯稿**。联网核实后补 [10] CommIN 2310.01130；[11] SING 2503.12484；[12] CDDM 2309.08895（GLOBECOM'23）；[13] Pei 2406.06644；[14] Grassucci 2306.04321；[15] Lu 综述 COMST 26(1):41–79, 2024。
- **M2 基线含糊、未等化**：部分属实。B5 与 Ours 当前为同代码路径重复标签，已如实说明；等化轮次/步数、能量/CPU 时间阻塞。
- **M3 理论**：P_R 符号冲突在当前稿不存在（功率用 P_tx/P_max）；容量界改为松包络 `≲` 并区分源互信息与信道容量；A4 注明近乎平凡、条件增益降为启发式；Prop 1 正交条件写入命题首句；条件向量拆 train/deployed；α/β 理由已补。**已落纯稿。**
- **M4 场景/单位口径**：B=64 为 12 物理链路 minibatch；术语统一 telemetry；速率 `N_sc Δf b log2(1+γ)`；dBm→线性 `p[W]=10^{(P_dBm-30)/10}`。**已落纯稿。**
- **M5 多模态未配对、A7 无变化**：属实，**待拍板**是否把首条贡献降为 image-centric encoder with text/telemetry branches。
- **M6 两指标排序相反**：已写明主张以归一化 Recon 为准，PSNR 仅次级诊断。**部分纯稿。**
- **M7 统计协议已写未执行**：标题改为 "Planned … (not yet applied)"，声明未用于现报数字、不做显著性主张。**已落纯稿。**

## MINOR
A6 无效消融行移出表格；em-dash 插入语已改；PPO 超长状态句已拆；telemetry 术语统一；表题注明 std 见 Table III。待办：图表分组/seed 带/色盲配色；[1][2] 卷期页码、[3][4] 会议页码待补。

## 待用户拍板
1. C2 分配器：保留骨架待验，还是降级为框架组件？
2. C4 体裁：期刊长文（先跑完阻塞实验）还是 workshop 短文（压缩 Sec VII）？
3. M5 首条贡献：保留多模态待验证，还是降为 image-centric？
4. M6 主张指标：确认以 Recon 为准（现稿已按此写）。

---

# 第五版评审（P0 理论一致性 / P1 复现与补充）· 2026-12-26

核对基准：`main.tex` + 已装环境（torch 2.14.1+cpu / tv 0.29.1+cpu，版本号非笔误）。

## P0（已落纯稿）
- **式(14)-(15) 接收端信息界**：原链条误用真实 $Z_N$ 信息；已改为 $I(X;\tilde Z)\le I(X;\tilde Z_R)+I(X;\mathbf c\mid\tilde Z_R)$，容量界作用于 $I(Z_R;Y_R)$（数据加工 $I(X;\tilde Z_R)\le I(Z_R;Y_R)$），$E_h$ 对衰落取平均；注明源互信息≠信道容量、松包络。
- **条件变量统一**：区分接收端可观测 $(\tilde Z_R,\mathbf c)$ 与理想数据条件 $(Z_R,\mathbf c)$；$e_{\mathrm{mean}}$ 标注为先验均值偏差+条件估计差距的合成量；$\varepsilon_{\mathrm{TV}}$ 与 $\varepsilon_{\mathrm{MMD}}$ 拆分；KL 目标分布补 $\mathbf c$；无条件基线 $\varepsilon_{\mathrm{TV}}(\theta,\varnothing)$ 已定义。
- **诊断条件改名**：$\mathbf c^{\mathrm{dep}}\to\mathbf c^{\mathrm{diag}}$，新增 Table I 逐项来源/可得性/是否用真值；摘要、贡献清单同步为 diagnostic-only 四项缺口（oracle CSI、场景 type、power-dependent SNR、fixed Doppler）。
- **PPO 动作 vs 每 link**：如实写当前实现为全局 32 维 mask + 三个全局比值 $a_p,a_b,a_f$，经确定性比值映射到 MPC 天花板；逐 link 策略未实现，属待做模型。
- **固定投影 vs 可变 k**：$P_R,P_N$ 固定 $r_{\max}=16$ 正交投影；$k$ 只选坐标/速率，不改变投影；$r_{n,m,t}=\min(k,r_{\max})$；理论条件于固定 $r$。
- **Prop2/3 方差与协方差**：式(20) 保留先验采样偏差项；定义 $\sigma_\theta^2,\sigma_{\mathrm{data}}^2$；式(21) 加 $C_{\mathrm{cov}}$ 交叉协方差项，注明仅条件独立假设下消去。
- **MMD 不受 Pinsker 界**：Pinsker 只约束 $\varepsilon_{\mathrm{TV}}$；MMD 为经验诊断；摘要/指标定义同步改写。
- **A5 可检验化**：改为 $\mathbf c\perp X\mid Z_R$，注明 $\gamma\leftarrow p$ 可能携带 $X$ 信息，$I(X;\mathbf c\mid\tilde Z_R)>0$ 时增益不能全归因先验匹配。
- **Prop1 补全**：$P_R=A^{\mathsf T}A,\ P_N=I-P_R,\ \tilde Z_R=A^{\mathsf T}Y_R$；一般 $A$ 误差为 $\|A^\dagger\eta_R\|$；soft consistency 用 $A^\dagger$；定义 $\lambda,\varepsilon_{\mathrm{dc}}$。

## P1（部分纯稿，部分阻塞）
- 训练/评估目标分离：已写明评估与奖励用 $U_{\mathrm{recon}}$，$U_{\mathrm{task}}$ 仅训练正则；未把 $\alpha$ 置 0（代码权重待改）。
- 队列/电池动力学：补 $Q_{n,t+1}=Q_{n,t}+a-RT$、$e_{n,t+1}=e_{n,t}-e$；轨迹连续标为启发式。
- 率可行性：定义 $m_{\mathrm{bits}}$、OFDM 时隙速率，导频开销当前省略；$r_{n,m,t}$ 写入约束。
- FiLM 原始文献已补引；版本号核对无误。
- 仍阻塞：deploy-conditioned 重训、condition dropout/zeroing 公平对比、等化 reverse steps/预算、逐模态指标、held-out 显著性。
- 待办：MPC 线性代理方程/求解器/rounding、12 维状态归一化、批次采样方式、[1][2] 卷期页码、式(5)-(21) 正文逐条编号引用。

---

## Q. 第六版：面向 TMLCN 的三 ML 支柱定位重构（2026-12-26）

### Q0 期刊口径核验（已联网）
- TMLCN policies-guidelines：确实"particularly encourages papers that simultaneously advance both the fields of ML and wireless networking"；倡导代码/数据/产物公开可复现；2026 APC US$2160、2027 US$2245；ORCID 必填。来源：comsoc.org TMLCN policies-guidelines。
- 备忘所列引用核验：
  - arXiv:2212.00490 = DDNM，Y.-H. Wang, J.-W. Yu, J. Zhang, 2022，null-space 扩散逆问题，**属实已引**（bibitem `ddnm`）。
  - arXiv:2509.23905 = Sun 等《Integrated Communication and Control for Energy-Efficient UAV Swarms》(MAHPPO-AM, action masking)，**并非**备忘暗示的混合动作耦合策略梯度理论文献；相邻但不对应其论断，未按备忘引用。
  - arXiv:2603.22375 = Cai 等《Three Creates All: You Only Sample 3 Steps》少步蒸馏，**并非** FiLM/CFG 条件注入文献；张冠李戴，未引。
  - ScienceDirect S1874490726001564、IEEE 11554323、MDPI 14/9/1036、ORLE HAL tel-05386740：未 fetch 核验，暂不引用，待核元数据后再入 bib。

### Q1 支柱 1：条件先验在 range-null 耦合下的可识别性/泛化
- **可落纯稿（已做）**：V 节新增 Prop.4 条件可识别性间隙 Δ(θ)=E‖E_pθ[Z_N|Z̃_R,c]−E_pdata[Z_N|Z_R,c]‖²，三项分解 ≤ L_R²E‖η_R‖² + W₂²(p_train(c),p_dep(c)) + ε_approx²(θ)；已注明是均值层可识别性分析、常数为示意、未证明紧致、当前 stub 未实测任一项。
- **阻塞（需跑批/代码）**：per-SNR Δ(θ) 曲线；条件覆盖度 vs null MMD/重叠；leave-one-SNR-out（训 −5~10、测 15~25）；range/null MSE 分列；条件分布偏移度量。
- **定位**：Prop.2/3 仍保留为总重建误差通信-生成联合分解；备忘建议把 Prop.2/3 改写为可识别性间隙上界——此重写涉及理论框架定位，待拍板。

### Q2 支柱 2：FiLM 条件的轨迹几何
- **现状核对**：IV-B 仅描述 FiLM 逐层仿射调制，无轨迹分析；备忘的 α_t(c) 步长比、null-score 条件差异投影、条件分量置换重要性、FiLM vs concat 消融，**均无现有代码/产物支撑**。
- **阻塞**：α_t(c) per-SNR 曲线；cond/uncond null-score 子空间投影；γ_f,β_f 对条件分量敏感性；concat 受控消融。
- **诚实关联**：条件分量敏感性可顺带回答"oracle CSI-error 是否必要"，但须先有 deploy-conditioned 模型。

### Q3 支柱 3：hybrid PPO 离散-连续耦合诊断
- **属实遗留**：global 32 维 Bernoulli mask 与 per-link 变量 q/p/b/f 定义不自洽；B6/B7/B8/Ours 逐值相同（见 C2）。
- **阻塞/待拍板**：动作→分配确定性映射（top-k、σ 投影、straight-through/Gumbel/top-k 松弛）与梯度路径说明；离散/连续 log-prob 方差比；分离 clip vs 统一 clip；条件连续头 π(a|q,s)；约束投影对齐式(6)-(10)。
- **降级预案**：若 allocator 仍接不进重建，Part C 改为"动作耦合诊断 + 设计建议 + negative result"，不主张分配优势（与 C2 选项 b 一致）。

### Q4 实验重排与结构重构（备忘建议）
- 主结果表：held-out、3 seed mean±std、range/null/total MSE、latent PSNR、MMD；unconditional/no-CSI、oracle-conditioned、deploy-conditioned 三行；FiLM vs concat、fixed vs adaptive steps 消融。
- 机制验证 → 支柱 1/2/3；负结果与限制诚实呈现。
- 章节：Intro 问题重述为条件生成逆问题；Related Work 三小节（扩散逆问题/null-space、条件注入 FiLM/CFG、hybrid-action RL in wireless）；System Model 压通信细节并加可识别性段落；Framework 按三支柱组织；Experiments 主结果→机制→负结果。
- **注意**：三支柱贡献清单改写、Intro 问题重述、章节整体重构会改动论文定位与既有贡献主张，与未决决策 C2/M5/M6/任务头去向耦合，需先拍板再整体落地；当前仅落理论框架与已核实引用，未重写贡献列表。

### Q5 投稿前最低清单（备忘）
- 必须：deploy-conditioned 重训（移除 ‖ĥ−h‖，说明 type/SNR/Doppler 来源）；held-out 70/15/15 + 3 seed mean±std；range/null MSE 分列；FiLM 敏感性/α_t 轨迹；动作空间定义自洽；解释 B6–B8/Ours 相同原因或删除分配优势声称。
- 强烈建议：leave-one-SNR-out、null-score 投影、覆盖度-vs-null MSE、分离 clip 诊断、FiLM vs concat、代码/诊断 JSON 公开。
- 可降级：VisDrone 分类指标 → 编码器侧辅助诊断附录；allocator 对比 → 动作耦合分析 + negative result。

### Q6 本轮编译
- `main_tmp.pdf` 9 页，0 错/0 未定义引用，仅 4 处轻微 overfull；`main.pdf` 仍被 wpspdf 锁定，交付以 main_tmp.pdf 为准。


---

## R. TMLCN 三支柱定位重构已落稿（2026-12-26，用户拍板后执行）

### 拍板结论
正式转向 TMLCN 三支柱定位；期刊长文格式；分配器降级为 hybrid 动作耦合诊断 + 设计建议 + negative result；Prop.2/3 改写为可识别性间隙上界。

### 已落稿改动
- **格式**：`\documentclass[journal,10pt]{IEEEtran}`；新增 IEEEkeywords；标题改为 “FALCON: Learnability of Conditioned Diffussion Priors for Range--Null Reconstruction in Low-Altitude Wireless Networks”；作者改为期刊式 `\author{...\thanks{...}}`；新增 `\appendices`（Appendix A 放 encoder-side 辅助分类表 tab:aux）。
- **Abstract**：重写为 Problem（条件生成逆问题）/ Approach（三 ML 问题）/ Theory（Δ(θ) 与三项分解）/ Evidence and scope（training-split + 诊断未执行 + 分配器 negative result + diagnostic-only 条件）。
- **Intro**：问题重述为条件生成逆问题的可学习性（式(1) 观测模型、partial identifiability / condition shift / non-differentiable sampling）；三问 Q1–Q3；贡献清单改三支柱，每支柱带 Status（analytic / definition / negative result; diagnostics pending）；明示不主张分配器优势、encoder 非贡献。
- **Related Work**：拆为 4 小节：JSCC 与生成式语义通信；Diffusion for inverse problems and range–null restoration（新增 DDRM 2201.11793、DDNM 2212.00490）；Conditioning: FiLM and guidance（新增 CFG 2207.12598、FiLM）；Hybrid-action RL in wireless（新增 Si 等 GLOBECOM 2023 2309.16713、Sun 等 MAHPPO 2509.23905）；每节结尾写“本文 ML 差异”。
- **System Model**：新增 III-E Conditional Identifiability Problem（式(12) m_θ、式(13) Δ(θ) 定义）。
- **Framework**：重排为 Overview+Table II（三支柱对象/观测量/状态）、Encoder、Range–Null Conditional Diffusion as a Conditional Generative Inverse Problem、FiLM Conditioning and the Denoising Trajectory（式(14)-(17)：FiLM、α_t(c)、D_t(c)、S_j；含 permutation importance P_j、FiLM vs concat、反向采样伪代码步骤）、Hybrid-Action Allocator: Action Map and Coupling（式(18) 已实现动作映射、因子化似然 π=π(q)π(a|q,s)、诊断 D1 q-flip log-prob shift、D2 梯度方差比 ρ、D3 clip 对比、四条设计建议、negative result）。
- **Theory**：Prop.1 保留；新增 V-D Conditional Identifiability Gap Bound：Prop.2 间隙上界 Δ(θ) ≤ 2L_R²E‖η_R‖² + 4L_c²W₂²(p_train,p_dep) + 4ε²_approx（含 proof sketch；L_c 定义为 discrepancy map 的 Lipschitz 常数）；Prop.3 以间隙锚定的总重建误差恒等式（式(29)）与合并上界（式(30)），C_cov 显式保留；删去旧 Prop.2/3/4；`Proven vs. heuristic` 更新；TV-proxy conditioning benefit（A4）保留。
- **Experiments**：更名 Experiments and Diagnostic Protocol，依次为 Setup / Baselines and Ablation Variants / Preliminary Main Results (Training–Split) / Measurement Definitions and Fairness Caveats / Pillar-1 Diagnostics (sec:p1) / Pillar-2 Diagnostics (sec:p2) / Pillar-3 Hybrid-Action Coupling Diagnostics and Negative Result (sec:p3) / Evidence Status Summary (Table VI)；所有诊断均写明“未执行”，无新数字。
- **Follow-Up**：更名 Validation Status and Required Follow-Up，7 项：deploy-conditioned 重训（放首位）、held-out 三 seed + 显著性、Pillar-1 诊断、Pillar-2 诊断、Pillar-3 耦合诊断、基线等化、任务头辅助诊断。
- **Discussion and Limitations**：更名并重列 7 条限制（oracle condition / training split / allocator negative result / pillars 未执行 / 理论假设 / 分辨率与任务代理 / 无 held-out 或显著性声称）。
- **Conclusion**：按三支柱重写。
- **新增引用**（均已联网核实元数据）：ddrm arXiv:2201.11793；cfg arXiv:2207.12598；hybriduav arXiv:2309.16713（GLOBECOM 2023）；mahppo arXiv:2509.23905。

### 编译
- `main_tmp.pdf`：12 页，两遍 pdflatex，0 错、0 未定义引用/文献；剩余 2 处轻微 overfull（式(29) 6.4pt、基线表 14.6pt）。`main.pdf` 仍被 wpspdf 锁定。

### 作者信息更新 (2026-12-26)
- 标题页作者块改为 5 位作者：Qinmin Wang, Zixin Wang, Liang Han, Yonghui Zi, Jingyu Lin；含单位、邮箱、ORCID、通信作者 Jingyu Lin、基金 GKY-2025BSQDK-46。
- 文末 References 之后新增 Author Biographies（据用户提供信息整理）。
- 重编译 main_tmp.pdf：13 页，0 错、0 未定义引用。

---

# S. 第七版评审核对与纯稿修订（2026-12-26）

## S0. 新增代码 / CSV 核实（本轮关键事实）

1. **B6/B7/B8/Ours 的分配量确实不同。** E1 聚合 CSV：SNR −5 dB 时 mean power = 4.500（B6）/14.359（B7）/9.000（B8）/4.485（Ours）；bandwidth = 1.667/8.279/3.333/2.812；compute = 8.333/32.164/16.667/10.781。但逐 SNR 计算四者的 recon 最大极差 ≤ 0.00132、PSNR 最大极差 ≤ 0.0147 dB（−5: .00132/.0107；0: .00015/.0063；5: .00077/.0060；10: .00007/.0042；15: .00044/.0147；20: .00089/.0025；25: .00012/.0058）。"逐值相同"只在 3 位小数（PSNR 2 位）成立。
2. **env.py step 的连续分配已接入前向。** `cont→p_frac=cont[:,0]/budget_P`（budget_P=27）→ `transmit(power=p_frac)`：`sigma2=sigma2_0/p_frac`、`eff_snr=snr+10log10(p_frac)`；`b_frac→rho=clamp(b_frac·log2(1+γ)/log2(1+1/σ2_0),0.15,1)→k=round(rho·32)→mask=从|z| topk`；`c_frac→receiver.reconstruct(compute_frac=c_frac)`（反演步数预算）。`ours` 与 `drl_only` 在 `allocate` 中均返回 `action["continuous"]`，区别仅在 ceilings：Ours 用 MPC ceilings（约 (9, 3.33, 16.67)），drl_only 用满预算 (27, 10, 50) → 两者比例几乎相同、绝对量差 ~3 倍。
3. **策略的离散 keep mask 未接入。** `env.step` 从未读取 `action["mask"]`；mask 由 `|z|` top-k 重算。→ Pillar-3 的离散半支无法影响奖励，PPO 中它的 log-prob 只贡献无奖励信号的梯度。
4. **传输 range 切片固定为前 rank=16 维。** `z_sel=z*mask`（32 维）后 `z_r_obs=y[:, :rank]` 取前 16 维；top-k 选中的坐标（跨 32 维）不决定哪些坐标被传输。另：rho 在低 SNR 对 Ours/B6/B8 被 clamp 到 0.15（B7 不减到）。
5. **功率口径与旧稿不符。** 代码没有 dBm→W 转换：27（dBm 标签）只作为归一化分母；`p_frac∈[0,1]` 是乘在 `sigma2_0` 上的相对功率。旧稿 III-D "converted to linear power p[W]=10^((P_dBm−30)/10)" 与代码不符，已改为"归一化为相对功率乘子"。
6. **两张图与 CSV 一致，无映射错误。** `semantic_utility_vs_snr.png` 原图看起来"缺 B5"是因为 B5≡Ours 覆盖；数值逐点等于 agg CSV。已用 agg CSV 的 `*_std` 列重绘并加 ±1 std 阴影（`results/E1/plot_snr_bands.py`）。
7. **E1 没有 per-seed CSV**（每 seed 仅 checkpoint.pt 与 train_history.json；只有 agg CSV 含 mean/std）。Holm 配对检验缺逐 seed 原始值，重跑时需同时保存 per-seed CSV。
8. **Fig.1/2 现在有 std 带**；但误差带只反映 3 seed 训练方差，不代表显著性。

## S1. 第七版意见逐条核对与分级

### 一、证据与贡献不匹配

| 评审意见 | 核对 | 本轮处置 |
|---|---|---|
| 三支柱 2.5/3 pending，只剩理论+training-split；建议先跑 VI-E–VI-G 或改 position/framework paper | **属实**（P1 诊断未跑、P2 未跑、P3 只有 D0） | 摘要末句明示 "a framework and diagnostic protocol"；未改标题、未改三支柱贡献（定位属用户拍板项，见 S4） |
| Recon .588 vs .407 是唯一亮点但 training-split；B5 与 Ours 同代码路径重复标签 | **属实**（baselines `_map`：B5_FALCON 与 Ours 同 `_flags("ours")`；B7=drl_only；B4=A1） | Table I 脚注写明 B5 同路径、非独立基线；Table III 脚注写明 A2=B7 配置、A7=Ours 配置；真正 B5 消融待做 |
| PSNR 全负且与 Recon 排序不一致；建议 LPIPS/SSIM 潜空间版或可视化 | **属实** | Table I 脚注追加负 PSNR 说明（引 Sec VI-D）；指标/可视化未做（阻塞） |
| B3 GAN-SC .156 近随机是欠训练判别器，修好或删行并说明 | **属实** | Table I 脚注写明同 200-episode 预算、判别器欠训练、近随机反映预算而非方法上限；未删行；重训待算力 |
| P3 negative result 仓促（B6–B8/Ours 全同可能只是 allocator 输出没传导），先验证再定性 | **部分属实**：连续支已传导且有差异；离散 mask 未传导；recon/PSNR 极差 ≤.0013/≤.015 dB | VI-G 改为精确 negative result + **D0 forward-path audit（已执行）**；写明"连续资源分配不同但重建无变化；策略 keep mask 未接线；原因待诊断"；不再把耦合机制当已证解释 |

### 二、理论部分

| 评审意见 | 核对 | 本轮处置 |
|---|---|---|
| Prop.2 依赖未验证 Lipschitz / 不可测 ε_approx；给可实证替代量（κ̂、W₂）与三项一一对应；写清何时有信息量 | **属实** | Prop.2 后新增三项↔代理一一对应（$T_R$↔κ̂ 的 plug-in $\hat T_R=2\hat\kappa^2\sigma^2$；$T_c$↔$\widehat W_2^2$（逐坐标 1-D $W_2^2$ 求和为上界，或 sliced-Wasserstein）+ 经验有限差斜率；$T_\varepsilon$↔条件均值残差 + 非参 $\hat m^*$ 的估计误差）；写明 (i)(ii)(iii) 信息量条件与主导项解释 |
| (A4) conditioning benefit 近乎同义反复，删或降级附录并加粗 heuristic | **属实** | 移入附录 B《TV-Proxy Conditioning Statement (Heuristic)》，开头声明 heuristic、未被任何命题使用、当前模型未验证 (A4)；V-A 的 (A4) 改为指针；正文 Remark + Proven vs heuristic 同步 |
| Prop.1 只有正交行闭式，补伪逆/软一致推导 | **属实** | 重写 Prop.1：(a) hard DC 一般 A：$z̃_R-Z_R=A^\dagger\eta_R$、$\|z̃_R-Z_R\|^2=\eta^T(AA^T)^{-1}\eta$，正交行退化为 $r\sigma^2$；(b) soft DC（Tikhonov）：SVD 一般 A 闭式（噪声系数 $\lambda\sigma_i/(1+\lambda\sigma_i^2)$、先验侧 $1/(1+\lambda\sigma_i^2)$），正交行退化为 Eq.(27)，并给出期望闭式 $(1-\hat\lambda)^2\varepsilon_{dc}^2+\hat\lambda^2 r\sigma^2$ |

### 三、写作与结构

| 评审意见 | 核对 | 本轮处置 |
|---|---|---|
| 摘要太长、限定语过密；留 3–4 句核心定位 | **属实**（原摘要约 380 词） | 重写为 4 句 ≈220 词；限定语移入 Table VI / Sec VII / 脚注 |
| Fig.1/2 缺 seed band | **属实** | 两图用 agg CSV `*_std` 重绘 ±1 std 阴影，caption 同步 |
| 表内负 PSNR 加脚注 | **属实** | Table I 脚注 + Table III 引用同脚注；正文 VI-D 解释 |
| Table I "Uses truth now" 是最大可部署性硬伤；III-B 加粗警告 + deploy-conditioned 预期影响（定性） | **属实** | III-B 新增加粗 Warning：6/8 维依赖接收端不可得量；给出 deploy-conditioned 预期影响 (a) shift 项增大（SNR 估差 ~0.5–1 dB + 去 oracle CSI；诊断 gap 为下界）(b) noise 项不变、为下界地板 (c) 条件增益 .588 vs .407 仅为诊断条件下估计 |
| 32×32×3 分辨率提前到 Setup 第一段并解释为何仍选 VisDrone | **属实** | Setup 首段开头新增 "Resolution." 段：32×32 为使 CPU 扩散实验可行、小目标丢失；VisDrone 仍保留因真实低空 UAV 图像+公开可复现，重建目标是 encoder latent、分类头仅辅助诊断 |
| 术语 "conditional identifiability gap" 与 "prior mismatch" 混用 | **属实**（V-C、VI-D 残存） | 全文删除 "prior mismatch/prior-mismatch"：MMD 代理统一为 "null-prior discrepancy proxy"；gap 段改为 "discrepancy statistic" |
| 索引词补 Wasserstein distance、data consistency，去过泛词 | **属实** | 索引词改为：Conditional diffusion, generative inverse problems, identifiability, range–null decomposition, FiLM conditioning, Wasserstein distance, data consistency, hybrid-action reinforcement learning, low-altitude wireless networks（删 semantic communication） |

### 四、投稿前最低实验清单（6 项）状态

1. [ ] held-out 三种子重训 + 配对显著性（管线已有；本机算力阻塞；且 E1 无 per-seed CSV 可供配对）
2. [ ] B5 改真正结构消融（未做，需重训去一组件 checkpoint）
3. [ ] 各 baseline 训练轮数 / 反演步数对齐（未做，稿件已标 pending）
4. [ ] A1 与条件版同 epoch 对比（未做）
5. [ ] Pillar-1 per-SNR gap 分解 + leave-one-SNR-out（未做；代理已定义；依赖 held-out）
6. [x] Pillar-3：先验证 allocator 输出传导 → **D0 已执行**（连续支已接入；离散 mask 未接入；recon 对连续分配不敏感，原因待诊断）；[ ] D1–D3 未做（需先接线 mask）

## S2. 本轮已落稿（纯稿，不依赖新跑批）

- Abstract 重写（4 句）；IEEEkeywords 更新。
- Intro：修正 allocator negative result 表述（分配不同、Recon/PSNR 一致、mask 未接线）；Pillar 1 贡献补"三项↔代理"；Pillar 3 贡献补 D0。
- Table II（三支柱表）P3 状态改为 "No measured gain; D0 audit done; D1–D3 pending"。
- III-B：加粗 Warning + deploy-conditioned 预期影响 (a)(b)(c)。
- III-D：功率口径改为"归一化为相对功率乘子（代码无 dBm→W 转换）"，并写明 b/c 归一化与去向。
- IV-D：删除"candidate explanation = identical logs"；加入 D0 结论（连续支接入、mask 不用）、−5 dB 功率数值例、极差 0.0013/0.015 dB。
- V-A：(A4) 改为指向附录 B 的 heuristic 指针；A5 末句引用附录 B。
- V-C：Prop.1 重写（SVD 一般 A 闭式 + 正交行特例 + 期望闭式）。
- V-D：Prop.2 后新增"三项↔可实证代理 + 信息量条件"段；删除正文 Conditioning benefit 块，改为 Remark 指针；Proven vs heuristic 更新。
- 新增附录 B（TV-proxy conditioning statement，heuristic）。
- VI-A Setup：Resolution 首段 + 保留 VisDrone 理由。
- Table I caption 更新（分配日志不同但 Recon/PSNR 3 位小数一致）+ 脚注（负 PSNR、B3 欠训练、B5 同路径）。
- Fig.1/Fig.2 重绘（±1 std 阴影）并更新 caption（"Seed bands are not shown" 已删）。
- Table III caption（A2=B7 配置）+ 脚注（A2/A7 与 Ours 一致不构成因果证据；PSNR 脚注）。
- VI-C bullets：allocator bullet 更新；recon vs PSNR bullet 改引 sec:defs。
- VI-D：新增 label `sec:defs`；MMD 代理统一为 "null-prior discrepancy proxy"。
- VI-G：重写为 D0（已执行）+ 剩余 D1–D3；写明"原因待诊断"。
- Table VI（Evidence status）：新增 P3 D0 行；更新 P3 行。
- VII 第 5 项（Pillar-3：D0 已做，待接线+重跑+D1–D3）；第 6 项补 B5 真消融、潜空间感知指标、B3 判别器处置。
- VIII Discussion/Limitations：预算句、allocator 条、理论假设条更新；结论更新。
- 少量排版修复：C_cov 拆分三行（消除 6.4pt overfull）；基线表 B5 行缩短（消除 14.6pt overfull）。
- 新文件 `results/E1/plot_snr_bands.py`；覆盖 `results/E1/figures/recon_vs_snr.png`、`semantic_utility_vs_snr.png`。

## S3. 本轮编译

- `main_tmp.pdf`：**14 页**（较上轮 +1 页：附录 B + 代理段 + Prop.1 展开），775611 字节；两遍 pdflatex，0 错、0 未定义引用、**0 overfull**。
- `main.pdf` 仍被 wpspdf 锁定，未覆盖；关闭 WPS 后回写。
- 编译中间文件：`manuscript/compile_pass1.txt`、`compile_pass2.txt`（可删）。

## S4. 待用户拍板 / 阻塞

**拍板项**
1. 是否按第七版建议再往 "position/framework paper" 靠（改标题/摘要去掉系统贡献语气），还是维持 TMLCN 三支柱并等 held-out 实验？本轮只在摘要末句加了 "framework and diagnostic protocol"，未改标题。
2. "negative result" 的精确表述是否接受（"分配不同、Recon/PSNR 不变、mask 未接线、原因待诊断"），以及是否同意 D0 只报事实不归因耦合机制。
3. B3 GAN-SC：修判别器重训，还是删行并说明（本轮仅在脚注说明欠训练）。
4. 是否投入算力做 held-out 三种子 + 保存 per-seed CSV（Holm 配对检验必需），或按 framework/diagnostic 形态先投。

**阻塞（本机 CPU/内存无法闭环）**
deploy-conditioned 重训；held-out 三 seed 重训 + 显著性（保存 per-seed CSV）；B5 真消融；基线 epochs/reverse-steps 等化与 energy/CPU-time；A1 同 epoch 对比；P1 per-SNR gap（κ̂、Ŵ₂、条件均值残差）与 leave-one-SNR-out；P2 α_t/D_t/S_j 轨迹与 FiLM-vs-concat；P3 将 policy mask 接入前向后重跑 + D1–D3；LPIPS/SSIM 潜空间指标与重建可视化；B3 判别器重训；逐模态任务指标。

## S5. 标题更新（2026-12-26，用户指令）

- 标题由《FALCON: Learnability of Conditioned Diffusion Priors for Range--Null Reconstruction in Low-Altitude Wireless Networks》改为《FiLM-Conditioned Diffusion Priors for Range--Null Latent Reconstruction in Low-Altitude Semantic Wireless Links》（`\title` 与文件头注释同步；正文中 FALCON 仍作为框架名保留）。
- 重编译 `main_tmp.pdf`：14 页，775616 字节，0 错、0 未定义引用、0 overfull；标题页占 3 行，作者块与脚注正常。

## T. E12 held-out 三 seed 重训与 position/framework 改稿（2026-12-27）

用户指令："再往 position/framework paper 靠；投入算力做 held-out 三 seed 再投"。

### T1. 实验：E12 held-out 跑批（已完成，全部产物在 `results/E12_heldout/`）

- 跑批脚本 `run_e12_heldout.ps1`（stage1–stage4 / aggregate，逐任务断点续跑），日志 `results/logs/E12/`。
- 划分：70/15/15，训练 200 episodes × 50 slots，测试 `split=test`，20 episodes × 50 slots × 7 个 SNR（−5…25 dB），种子 {42,123,7}；仅 CPU，单进程串行（内存 ~0.9 GB 空闲，不能并发）。
- stage1（19:54–21:17）：Ours 三 seed 训练 + test 评测 + `--drop-csi-inference`（nocsi_inf）。
- stage2（21:18–23:44）：B1_DeepJSCC、B2_SC_VAE、B3_GAN_SC 三 seed 训练 + test 评测（同 200×50 预算）。
- stage3（23:44–00:48）：复用 Ours checkpoint，对 B4/B6/B7/B8 三 seed test 评测。
- stage4（00:50–01:35）：复用 Ours checkpoint，对 A3_noSaliency / A4_noDataConsistency / A5_fixedSteps 三 seed test 评测。
- 汇总：`aggregate_e12.py` → `{m}_agg.csv`；`summarize_e12.py` → seed 级均值±std；`paired_tests.py` → `paired_tests_seedlevel.json`（seed 级配对 t，n=3，Holm over 7 baselines）；`conditioning_test.py`（Ours vs nocsi_inf）；`ablation_tests.py` → `ablation_tests_seedlevel.json`（Ours vs A3–A5，Holm over 3）；`plot_snr_bands.py` 重绘 Fig.1/Fig.2（±1 std 阴影）；`report.py` → `report.json`。

### T2. 关键数字（3 seed 均值±std，跨 SNR 均值）

| 方法 | Recon | PSNR | Utility | range_mse | null_mse |
|---|---|---|---|---|---|
| B1_DeepJSCC | .052(.046) | −1.45(.63) | .153 | 1.28 | .26 |
| B2_SC_VAE | .101(.027) | −1.20(.34) | .179 | .89 | .41 |
| B3_GAN_SC | .001(.001) | −2.31(.55) | .019 | 1.54 | .34 |
| B4_DM_noCSI | .104(.051) | −0.30(.46) | .169 | 3.44 | 1.91 |
| B6_Greedy | .084(.027) | −0.58(.21) | .163 | 3.44 | 1.81 |
| B7_DRL_only | .186(.124) | +0.71(.89) | .193 | 2.38 | 1.63 |
| B8_MPC_only | .126(.043) | +0.15(.33) | .176 | 2.46 | 1.67 |
| Ours | .102(.046) | −0.30(.43) | .169 | 3.44 | 1.91 |
| Ours_nocsi_inf | .104(.051) | −0.30(.46) | — | — | — |
| A3_noSaliency | .102(.102) | −0.33(.83) | .169 | 3.52 | 1.87 |
| A4_noDataConsistency | .062(.032) | +0.15(.20) | .157 | 1.95 | 1.97 |
| A5_fixedSteps | .163(.063) | +0.01(.52) | .188 | 3.38 | 1.71 |

- 资源（跨 SNR 均值，近似 SNR-平坦）：B6 p4.50/b1.67/c8.33；B7 22.23/6.11/30.64；B8 9.00/3.33/16.67；Ours 7.35/2.06/10.26。
- Ours 逐 SNR Recon：−5 dB .000、0 .002、5 .135、10 .217、15 .213、20 .133、25 .017（25 dB 崩塌与 5 步反向链吻合）。
- 显著性（Holm over 7 baselines，seed 级配对 t，n=3）：Recon 全部不显著（最接近 B1 p_holm=.46）；PSNR 仅 Ours vs B3 显著（p_holm=.0098）；Utility vs B3 .020；BAcc vs B3 .018；Accuracy vs B7 .044（Δ=.0008，可忽略）。
- 条件增益（held-out）：Ours vs nocsi_inf（同 checkpoint、推理时清零条件）Recon Δ=−0.0015，p=0.87（SNR 级）/0.69（seed 级）；PSNR Δ=−0.006 dB，p=0.71/0.60。→ training-split 的 .588 vs .407 亮点未复现，已从稿件全部撤下。
- 消融（Ours vs A3–A5，Holm over 3）：全部不显著（Recon p_holm ≥ .35）。诊断价值：
  - A3：kept_ratio=1.000（去掉 saliency gate 同时改变传输占用，非纯组件消融），三 seed 从 .022 到 .217 强烈分散。
  - A4：误差从 range 移到 null（range MSE 1.95 vs 3.44），低 SNR 崩塌消失（−5 dB Recon .121），高 SNR 衰减（25 dB .000）；与 Prop.2 的 κ̂ 项方向一致。
  - A5：固定 13 步（compute 缩放前）替代 20→5 自适应，−5–5 dB 基本不变，但 20/25 dB 的 Recon 恢复到 .278（Ours 为 .133/.017）→ 高 SNR 崩塌归因于反向链长度而非条件，支撑 Pillar-2 前提（仅 3 seed，写作 diagnostic lead）。
- 旧 E1 training-split 数字（.588/−6.99 等）与"变体不变"结论全部作废（已从稿件删除）。

### T3. 稿件改动（main.tex，position/framework + E12）

- 文件头注释、摘要、Intro「Position of this paper」+ 三条 Claim（各带 Evidence 与可证伪条件）。
- 第 V 节改名「FALCON: A Diagnostic Framework」，首段声明 reference instantiation / diagnostic harness。
- Sec VII Setup：Data split 改写为 E12 口径；Measurement 段、统计协议段、Baselines 段（B5 为重复标签、E12 等预算、删 B5 行）更新。
- 主结果整节替换为「Held-Out Main Results (E12)」：Table III（8 行，删 B5）、Table IV（Ours 逐 SNR）、Table V（A1–A5 消融，全为 held-out 数字）；Fig.1/Fig.2 改为 E12 ±1 std 图；6 条 bullet 解释；新增「Ablation diagnostics」段（A3–A5 三条诊断）。
- Pillar-1 首段、Pillar-3 整节、Table 1（tab:pillars）、Table VI（tab:status，含新增 P2 reverse-chain length probe 行）、Open Validation Agenda、Discussion/Limitations、Conclusion、Appendix A 表（tab:aux）全部改写为 E12 口径；Related Work / System Model 中「conditioning gain」「negative result」措辞改为「sensitivity to condition」「coupling diagnosis」。
- `\graphicspath` 指向 `../results/E12_heldout/figures/`。

### T4. 本轮编译与核对

- `main_tmp.pdf`：15 页，853,839 字节；两遍 pdflatex，0 错、0 未定义引用、0 overfull（仅 underfull 警告）。
- 核对：摘要/结论数字逐项对 `paired_tests_seedlevel.json`、`ablation_tests_seedlevel.json`、`*_agg.csv`；Accuracy vs B7 的显著项已如实写入正文与 Table VI；A5 固定步数（13 步）已读源码 `diffusion_cond.py:111-116` 确认；A3 kept_ratio=1.0 已读 `env.py:425-427` 确认。
- `main.pdf` 仍被 wpspdf 锁定，未覆盖；如需投递请关闭 WPS 后另存。

### T5. 仍未做（open agenda，已在 Sec. VIII / Table VI 声明）

deploy-conditioned 重训；Pillar-1 per-SNR gap 分解 / coverage / LOSO；Pillar-2 α_t、D_t、S_j 轨迹与 FiLM-vs-concat；Pillar-3 policy mask 接线后的 D1–D3 与等预算 D4；B3 判别器重训；B5 真结构消融；潜空间 LPIPS/SSIM 与重建样例可视化；逐模态任务指标；energy/CPU-time 对比。
