# FALCON 实测结果审计与回填注意事项（工作底稿）

> 目标论文：**FALCON: A Diffusion Model-Empowered Semantic Communication Framework
> for Low-Altitude Wireless Networks**。本底稿记录当前 CPU 骨架跑批的真实结果与
> 必须如实标注的局限；回填稿件前先读这份，避免把骨架级结果写成方法优势。

## 1. 跑批口径（已落地）

- 环境：Windows，Python 3.12.10，torch 2.14.1+**CPU**，12 逻辑核 / 16 GB 内存。
- 数据集：图像 **VisDrone2019-DET**（train 6471，10 类，缓存 `E:\data\visdrone\_cache_train.pt`）；
  文本 SST-2（BoW）；时序 UAV 遥测 CSV 滑窗。
- 种子：42, 123, 7；训练 200 episodes × 50 slots；评测 20 episodes × 50 slots。
- 指标：accuracy、**macro-F1（按类 F1 宏平均）**、PSNR、recon、semantic_utility、
  power/bandwidth/compute、gflops、violation_rate、energy。

## 2. 已确认的工程修复（回归 25 项 pytest 全绿）

1. `make_batch` 图像–标签配对错位：标签取自 `img_idx`，图像却被独立 `randperm` 重取，
   导致输入/标签错位、任务信号退化为随机。已改 `data.py`（备份 `data.py.bak_pairfix`）。
2. VisDrone 高分辨率 JPEG 逐张解码过慢：改为一次性解码入内存并持久化 `.pt` 缓存
   （备份 `configs\scenario_uav.yaml.bak_visdrone`）。
3. `metrics.py` 新增单标签 `macro_f1`，`env._task_metrics` 单标签路径返回 macro-F1。
4. E2 消融 PGF 字段对齐：`render_ablation_bar` 在 `variant` 缺失时回退 `method`；
   无独立 ablation CSV 时由 `*_agg.csv` 按方法聚合语义效用均值出柱状图。

## 3. 共享后端变体评测结果（E1，3 种子均值；B1/B2/B3 与 E2 待补）

| method | SNR | acc | macro-F1 | recon | utility | PSNR(dB) | violation |
|---|---|---|---|---|---|---|---|
| B4_DM_DeepJSCC_noCSI | 0 | 0.672 | 0.083 | 0.012 | 0.474 | 0.22 | 1.0 |
| B4_DM_DeepJSCC_noCSI | 10 | 0.673 | 0.083 | 0.208 | 0.533 | 3.58 | 1.0 |
| B4_DM_DeepJSCC_noCSI | 25 | 0.581 | 0.089 | 0.092 | 0.435 | 1.86 | 1.0 |
| B5_FALCON | 0 | 0.674 | 0.086 | 0.083 | 0.497 | 0.85 | 1.0 |
| B5_FALCON | 10 | 0.677 | 0.091 | 0.366 | 0.584 | 5.31 | 1.0 |
| B5_FALCON | 25 | 0.676 | 0.092 | 0.557 | 0.640 | 6.70 | 1.0 |
| B6_Greedy | 0 | 0.672 | 0.086 | 0.083 | 0.496 | 0.86 | 1.0 |
| B6_Greedy | 10 | 0.677 | 0.091 | 0.372 | 0.585 | 5.31 | 1.0 |
| B6_Greedy | 25 | 0.676 | 0.092 | 0.558 | 0.641 | 6.70 | 1.0 |
| B7_DRL_only | 0 | 0.674 | 0.086 | 0.081 | 0.496 | 0.86 | 1.0 |
| B7_DRL_only | 10 | 0.677 | 0.091 | 0.368 | 0.584 | 5.33 | 1.0 |
| B7_DRL_only | 25 | 0.676 | 0.092 | 0.558 | 0.641 | 6.71 | 1.0 |
| B8_MPC_only | 0 | 0.672 | 0.086 | 0.081 | 0.495 | 0.86 | 1.0 |
| B8_MPC_only | 10 | 0.677 | 0.091 | 0.370 | 0.585 | 5.32 | 1.0 |
| B8_MPC_only | 25 | 0.676 | 0.092 | 0.557 | 0.641 | 6.71 | 1.0 |
| Ours | 0 | 0.674 | 0.086 | 0.081 | 0.496 | 0.86 | 1.0 |
| Ours | 10 | 0.677 | 0.091 | 0.364 | 0.583 | 5.33 | 1.0 |
| Ours | 25 | 0.676 | 0.092 | 0.556 | 0.640 | 6.71 | 1.0 |
| B1_DeepJSCC | 0 | 0.670 | 0.080 | 0.000 | 0.469 | 2.29 | 1.0 |
| B1_DeepJSCC | 10 | 0.672 | 0.080 | 0.264 | 0.550 | 9.83 | 1.0 |
| B1_DeepJSCC | 25 | 0.671 | 0.080 | 0.689 | 0.676 | 14.13 | 1.0 |

## 4. 审计结论（回填必须遵循）

1. **多数类基线 = 0.671（class 3 car 占 VisDrone train 67.1%）。** 各方法 accuracy
   0.672–0.677，**与多数类基线基本持平**；macro-F1 仅 0.083–0.092，接近「全判多数类」
   的 F1（≈1/K=0.10）。**不能把 ~0.67 准确率写成任务性能优势。**
2. **分配策略变体（Greedy / DRL-only / MPC-only / Ours）指标几乎重合**：当前骨架里
   策略差异是占位逻辑，被塌缩的任务后端主导；E2 消融在任务指标上大概率也拉不开差距。
3. **可随 SNR 单调改善的只有重构侧**：recon 0.08→0.56、PSNR 0.86→6.7 dB、utility 同步上升；
   任务分类指标不随 SNR 改善。
4. `violation_rate=1.0` 为占位预算校验，非真实约束违反；gflops 为线性层粗估，数值极小，
   只能作相对量级参考。
5. `task_loss/recon_loss/prior_loss/kl_loss/gan_loss` 在评测 CSV 中为 NaN（该路径未下发），
   回填表格时不要引用这些列。

## 5. 任务头塌缩的根因假设（待逐项验证/修复）

- **任务头接在重构 latent `z_hat` 上**（`env.step` 中 `logits=self.head(z_hat)`），
  而非编码器语义 latent `z`；接收端未训练好时，任务头拿到的是漂移信号。
- **扩散接收端未用标准 DDPM 噪声预测目标预训练**（`prior_weight=0`），仅靠末端反向 MSE
  端到端回传，逆过程从纯噪声起步，重构偏弱、不稳。
- **容量/输入受限**：图像被压到 32×32×3（3072 维），高空小目标信息丢失；编码器融合到
  32 维 latent，再经线性头到 10 类。隔离探针（200 步）head_z 准确率 0.58–0.73 且波动，
  说明 32 维特征可分性不足。
- **类别不均衡未处理**：CE 无类别权重 / 平衡采样，倾向塌缩到多数类。
- **PPO 状态多为占位**（队列、能量、优先级、等待时延），策略学习信号与真实语义效用耦合弱。

## 6. 要得到可发表的任务指标，建议的修复顺序（未执行）

1. 任务头改接编码器 `z`（重构头/接收端只服务 recon 与 utility），分类与解耦重构分开优化。
2. 打开扩散先验噪声预测损失（`prior_weight>0`），先做 DDPM 预训练再端到端微调。
3. 类别加权 CE / 平衡采样；适当放大编码器与 latent 维度；输入保留更高分辨率或用预训练视觉骨干。
4. 补齐 PPO 状态的真实队列/能量/时延演化；评测同时报 accuracy、macro-F1、per-class 召回。
5. CPU 上先在 CIFAR-10/SST-2 这类均衡/小样本集上验证链路可学习，再回到 VisDrone。

## 7. 待办（OPEN）

- [x] B1_DeepJSCC 训练+评测完成（acc 0.670–0.672 / F1 0.080，重构 PSNR 优于 Ours）。
- [ ] B2_SC_VAE、B3_GAN_SC 专用基线训练+评测完成，补入上表。
- [ ] E2 消融（A1–A7 + Ours）跑批，核对消融差异是否可观测。
- [ ] 多种子方差、NaN/不可信结果剔除后，再回填 `docs/system_model_simulation.tex`、
      `docs/theoretical_analysis.tex`。
- [ ] 当前稿件缺摘要/引言/相关工作/结论/参考文献与可编译 main.tex，回填时需补齐骨架。
