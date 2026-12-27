# FALCON 评审待办 Backlog（2026-12-25，第二轮评审）

来源：用户粘贴的四组评审意见。状态标记：待办 / 进行中 / 已完成。

## 状态快照（2026-12-26 更新）
- **体裁已拍板**：**期刊长文**（不走 workshop/短文降级）；阻塞实验投稿前必须跑完，Sec VII 工程状态须转为正式实验或 Limitations。
- **三模态融合已拍板**：**保留为待验证贡献**，不降级；前置条件=标签配对 + 逐模态指标（阻塞跑批），当前不得主张融合增益。
- **待单独确认**：分配器 MPC–PPO 去留（期刊路线默认保留待验证，前置=约束层指标 + 显著性）；M1 arXiv 文献是否联网核验后补引。
- **纯稿批次已落地（2026-12-26，编译 7 页 0 错、41 测试通过）**：条件向量拆 deploy/oracle 并诚实标注 oracle 入训练、去 dropout 过度声明；FiLM `γ_f/β_f`、容量功率 `P_tx`；Prop2/3 量纲改 `e_mean`、Lipschitz 去 `≥1` 矛盾；A4/A5 弱化；U_s α=0.7 仅训练稳定说明。剩余纯稿：I0 阈值化、Prop1 条件入标题、Limitations 段、可用性声明、文献待核验后补引。
- **第三版评审已核对（2026-12-26）**：属实——任务头在编码器 latent（`env.py:461`）、reward 骑发射端常数；条件 onehot(type)/γ(p)/Doppler 亦为半真值；B6-B8/Ours 日志 identical；psnr() 未除信号方差、与 recon 尺度不自洽；A1 应条件于 Z̃_R；容量界缺 |h|²；缺速率可行性约束。部分属实——图 PNG 存在绘图映射问题（CSV 本身 B5/Ours 一致）；PPO mask 是 32 维全局 Bernoulli，非评审猜的 384 维。详见 PRE_SUBMISSION_REVIEW.md L–N。
- **主线定位**：任务定位=**重构导向的语义传输框架**（任务分类效用降级 future work，条目 2b 已落地标题/摘要/贡献点/结论）；图像=**保留 VisDrone 提分辨率**（条目 17，代码侧已按 dim 推断 side，64×64 只需把 image dim 改为 12288 并重建缓存）。
- **已完成（稿件理论 + 写作，编译 0/0/0，6 页）**：第 6–13 条理论严谨化；第 19 条摘要五段式；第 20 条断尾核查；第 21 条中 τ、LAWN 全称、k/Kmax↔r 关系、带宽-速率模型、oracle CSI、PPO 状态维度、MPC 松弛 QP 与 ceiling、扩散本体（MLP/ε-预测/祖先采样/FiLM）、e 单位与 dBm-线性、B4/A1 编号对应。
- **E7 已落地（代码层）**：内部 70/15/15 split；focal loss；混淆矩阵/逐类召回/诊断 JSON；range/null MSE、MMD 先验代理、重构时延；非平稳/突发压力开关；奖励权重覆盖；GFLOPs。
- **本轮代码预改造（不依赖跑批，16 项测试回归通过）**：① metrics 加 `empirical_kappa`（Prop.2 κ 经验代理）；② data 携带 `text_label`/`timeseries_label` 各自标签，图像 side 由 dim 推断（不再硬编码 32）；③ env 写入 `kappa_proxy`；④ evaluate 指标键补 `kappa_proxy`；⑤ recon/PSNR 统一到编码器 latent 同一空间并在稿件写明；⑥ 配置注释标注 image dim=side²·3 分辨率映射。
- **E7 初步实测**：单 seed 24ep 在 test 子集——任务头未泛化（Acc≈0.045，F1≈0.06），recon/null MSE/MMD 随 SNR 改善，range MSE 尚未到 rσ²。详见 `E7_IMPLEMENTATION_NOTES.md`。
- **仍待代码/实验**：分配器接线已落地（见下）；**待全量重跑**确认消融可区分。剩余：逐模态独立分类头（标签已就位，分类属 future work）；全量多种子显著性；基线等化/能耗/可视化/B3 曲线；κ(γ) 曲线；图例颜色；参考文献补全；稿件 System Model 同步 R=b·log₂(1+γ) 与 p→SNR 的速率-功率模型；P_max(dBm) 与线性功率归一化单位仍混用（评审项 21，待统一）。
- **新真实数据集（2026-12-26）**：`uwb_bregar` 后端已接入时序槽（`UwbBregarDataset`，CIR 幅度降采样+标量特征，NLOS/LOS 二分类），冒烟 2000 条平衡、无 NaN、env 前向+重构跑通，3 项单测通过；`miluv` 阻塞——仅多 GB zip，内部 ROS `.bag`+JPEG，本机无 rosbag/bagpy/rosbag2 且 Windows 无 ROS 工具链，需 Linux ROS 环境解析；当前仅包内 JPEG 帧可脱离 bag 取用。

## 一、致命问题（过审门槛）

- [~] **1. 划分训练/测试集（首要）**：内部 70/15/15 代码已存在，但 2026-12-26 核查发现 **变量遮蔽 bug**：`make_multimodal_datasets` 时序分支里 `split = ts_cfg.get("split", ...)` 覆盖了外层 `split`，导致 val/test 的内部子集也切到 train 片段（三类子集长度全=4529、索引全重叠），held-out 实际未隔离。**已修复**（时序分支改用 `ts_split`，不再覆盖外层）；回归测试 `test_factory_split_disjoint_no_shadowing` 守 train/val/test 索引互不重叠。E8 系修复前跑出、回测落在 train 子集，**作废勿回填**；E9 在真正不相交的 test 切片上重跑。
- [x] **2. 任务头未收敛，语义主张不成立**：已拍板走 **(b) 重新定位为"重构导向的语义传输框架"**，任务分类效用留 future work，标题/摘要/贡献点/结论已改；(a) 修头路线搁置。
- [~] **3. 消融出现多组完全相同数值（红旗）**：根因=分配 p/b/c 只进奖励/记账，未接入前向链路。**代码已接线**：p→有效 SNR/噪声方差，b→速率 R=b·log₂(1+γ)→top-k 保留坐标，c→反演步数；新增 `test_allocation_wiring.py` 守单调性关系。待全量重跑后核对各消融指标确实可区分，并在正文解释共享 receiver 下数值接近的机理。A6 仍是奖励权重占位。
- [~] **4. 基线不公平 / 疑似欠训练**：参数量审计 271.9k–284.4k、接收机恒 46.9k，跑批驱动统一轮次/步数/种子/LR；B3 GAN 短程冒烟不崩。B3 训练曲线与公平对比结论仍待全量跑批确认（欠训练数字不得写成胜出）。
- [x] **5. 负 PSNR 与 recon>0.5 口径矛盾**：代码与稿件已统一到编码器 latent 同一空间（recon=1−‖ẑ−z‖²/(‖z‖²+ε)，PSNR=10log₁₀(‖z‖²/(d·MSE))），并在 Measurement 小节写明参考方差；负 PSNR 系 MSE 超过信号方差所致。

## 二、理论分析修改

- [ ] **6. Rate–Distortion 名不副实**：现给的是必要性条件 I(X;Z)≥I₀ + 秩-r 容量上界，并非 R(D) 下界。改名 "Necessary Condition on Retained Information / Capacity Upper Bound"，或真正推一个关于 E d 的下界。
- [ ] **7. 马尔可夫链写法错误**：A1 应为 X→Z→(Z_R,Z_N)，Ẑ=Z_R+Ẑ_N，Ẑ_N~p_θ(·|Z_R,c)；Z_R、Z_N 同源于 Z，非链式生成。重核链式不等式 I(X;Ẑ)≤I(X;Z_R)+I(X;Z_N|Z_R) 的成立条件与条件独立性。
- [ ] **8. Prop 2 是平凡存在性命题**：给出 ε_prior 可计算度量（TV/MMD 形式），并在去噪器非扩张/Lipschitz 或后验方差收缩假设下证明 κ(γ) 有限且随 γ 单调；否则降级为定性误差分解。
- [ ] **9. 条件化收益命题是 A4 重述**：改为定量陈述——以 KL/TV（Pinsker）为锚给 ε_prior 上界，条件化改善量上界由 KL(p_θ‖p_data) 控制。
- [ ] **10. Prop 1 适用范围**：硬数据一致性（每步完全投影回观测）下成立；软 DC 需按正则参数 λ 重推，得 ‖Ẑ_R−Z_R‖≤(1+λ)… 形式界。
- [ ] **11. 式 (18) 细节**：E‖η_R‖²=rσ² 标注依赖 (A2)；交叉项在 η 与 (θ,c) 独立时用 Cauchy–Schwarz 收紧；写清 κ²(γ)rσ² 与 Prop 2 κ(γ)‖η_R‖ 的对应。
- [ ] **12. 条件熵不等式缺条件**：H(Z_N|Z_R,c)≤H(Z_N|Z_R) 需 c⊥Z_R（或说明相关性量级），补假设。
- [ ] **13. 容量上界套用语义互信息**：高斯信道界要求输入功率约束+高斯噪声；Z_R 非高斯，注明高斯近似/卷积界或包络。

## 三、实验与评估

- [~] **14. 训练动态证据**：task/recon/prior_loss 逐轮历史已落 train_history.json；prior_loss 已开启并缓降。完整损失/PPO 回报曲线与 seed 方差带待全量长训后出。
- [~] **15. 开销对比**：参数量/GFLOPs/编码器-接收机 CPU 时延已测量进 CSV 与 report；扩散多步反演 vs 单步基线的公平开销表待全量跑批。
- [~] **16. 验证理论命题**：range/null MSE、prior MMD、κ 代理已入管线并补 kappa_proxy 曲线绘图；range MSE≈rσ²、null 主导项、κ(γ) 单调趋势待全量重跑核对。
- [ ] **17. 数据集适配论证**：已拍板保留 VisDrone 提分辨率；代码侧图像 side 由 dim 推断（64×64 改 image dim=12288 重建缓存）。仍需在稿件补适配论证；本地无 AID/UCMerced/RESISC，换集需联网下载。
- [~] **18. Figure 1/2 补 seed 方差带**：逐种子 CSV 已落盘，聚合 CSV 带 `_std` 列；方差带与重叠曲线精简待全量跑批后出图。

## 四、写作、结构与细节

- [ ] **19. 摘要重写**：问题—方法—理论—结果—局限五行结构，局限一句话。
- [ ] **20. 断尾句清理**：全文逐段修 "are our reconstruction" / "the missing" / "and" / "channel" / "in Sec." / "listed in" 等残句。
- [ ] **21. 符号与结构清单**：
  - [ ] τ in U_s(x̃;τ) 未定义；
  - [ ] LAWN 首现正文给全称；
  - [ ] k_{n,m,t}、K_max 无数值；带宽预算如何决定投影秩 r=16 未打通；
  - [ ] 奖励带宽惩罚 λ_B·Σb 与信道模型脱节：SNR 公式只有功率，带宽不影响 γ；需把带宽纳入速率/容量模型；
  - [ ] ‖ĥ−h‖ oracle 量：明确训练是否使用，避免 train/deploy 不一致；
  - [ ] PPO 12 维状态与 4×3=12 链路对应关系（每链路独立还是全局特征）；
  - [ ] MPC 细节半页：linear proxy、松弛 QP 求解、ceiling 如何进入 PPO 动作空间；
  - [ ] 扩散本体：网络结构、ε/v-预测、采样器 DDPM/DDIM、条件注入方式；
  - [ ] e_{n,0}=100 单位；P_max=27 dBm 与线性功率混用统一；
  - [ ] 式 (16)/(18) 编号与正文引用；Sec. VI 标题层级；Table I 标题断尾；参考文献 [9] 补全；
  - [ ] B4 与 A1 同一消融但编号不一致，统一编号体系；
  - [ ] 图例 B3_GAN_SC 颜色与 Table I 核对。
