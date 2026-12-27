# Head-fix 重训工作底稿（2026-12-25）

目标：落实评审 Major 项①——任务头接编码器 latent、类别加权；重跑 E1 三种子后回填稿件。

## 代码改动（工程根 `C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt`）

- `src/lawn_semantic/env.py`
  - 任务头 `self.head(z_hat)` → `self.head(z)`（编码器语义 latent，`z_hat` 只用于重建）。
  - `_fit_class_balance`：从图像数据集统计类别计数；逆频率权重，上限 10，零样本类权重置 0；另存逆频率逐样本抽样概率 `sample_probs`。
  - 平衡采样**仅训练**生效；`do_train=False`（评测）时 `sample_probs=None`，走自然（不均衡）分布。
  - `_task_loss` 单标签 CE 传 `weight=self.class_weight`；多标签仍 BCE。
  - 新增 `balanced_acc`（逐类召回均值）与 `recall_per_class` 指标；`recall_per_class` 不入 CSV，`balanced_acc` 入表。
- `src/lawn_semantic/data.py`：`make_batch` 增加 `sample_probs`，提供时 `multinomial` 有放回抽样。
- `src/lawn_semantic/metrics.py`：新增 `balanced_accuracy`、`per_class_recall`。
- `src/lawn_semantic/evaluate.py` / `train.py`：`balanced_acc` 纳入评测与训练历史。
- `configs/scenario_uav.yaml`：`training.class_weighted: true`、`balanced_sampling: true`。
- 驱动：`D:\ace\falcon\run_e1_headfix.ps1`（Ours 共享骨干 → 6 共享方法评测 → B1/B2/B3 训练+评测 → plots）。
- 旧结果备份：`D:\ace\falcon\results\E1_prev_headfix\`。
- 测试：`pytest` 25 项全绿（Python312 解释器 `C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe`，PYTHONPATH=src）。

## 类别分布（VisDrone train, N=6471, 10 类）

counts = [1425, 209, 20, 4344, 72, 76, 15, 3, 31, 276]；
freq = [0.220, 0.032, 0.003, 0.671, 0.011, 0.012, 0.002, 0.000, 0.005, 0.043]。
多数类 class 3 = 67.1%；class 7 仅 3 张、class 6 仅 15 张。
加权后 class_weight（均值归一）≈ [0.53,1.16,1.16,0.17,1.16,1.16,1.16,1.16,1.16,1.16]。

## 训练集（平衡批次）末轮，三种子

| seed | acc | balanced_acc | macro-F1 | recon |
|---|---|---|---|---|
| 42 | 0.798 | 0.810 | 0.760 | 0.651 |
| 123 | 0.811 | 0.831 | 0.781 | 0.593 |
| 7 | 0.823 | — | — | 0.545 |

> 训练集平衡批次指标，不代表自然分布泛化；以评测 CSV 为准。

## 自然分布评测（已落盘，SNR 跨档均值口径待全量后汇总）

### B4 noCSI（共享 Ours 头部，无条件）
逐 SNR（acc / bal / f1 / recon / PSNR / util）：
- -5: 0.194 / 0.676 / 0.185 / 0.125 / -10.47 / 0.173
- 0:  0.194 / 0.674 / 0.185 / 0.303 / -9.40 / 0.227
- 5:  0.194 / 0.676 / 0.185 / 0.419 / -8.61 / 0.261
- 10: 0.193 / 0.674 / 0.183 / 0.502 / -7.93 / 0.286
- 15: 0.194 / 0.676 / 0.186 / 0.525 / -7.71 / 0.293
- 20: 0.194 / 0.675 / 0.184 / 0.518 / -7.77 / 0.291
- 25: 0.194 / 0.676 / 0.185 / 0.454 / -8.35 / 0.272

### B5 FALCON（条件化接收端，同头部）
- -5: 0.195 / 0.676 / 0.185 / 0.414 / -8.59 / 0.260
- 0:  0.195 / 0.675 / 0.185 / 0.548 / -7.45 / 0.301
- 5:  0.194 / 0.676 / 0.185 / 0.603 / -6.88 / 0.317
- 10: 0.194 / 0.674 / 0.183 / 0.629 / -6.60 / 0.324
- 15: 0.195 / 0.676 / 0.186 / 0.639 / -6.49 / 0.328
- 20: 0.195 / 0.676 / 0.184 / 0.642 / -6.45 / 0.329
- 25: 0.194 / 0.676 / 0.185 / 0.641 / -6.47 / 0.328

## 初步判读（待全量确认，勿写成结论）

- 任务头已脱离多数类塌缩：balanced_acc≈0.67、macro-F1≈0.18（旧 B4 F1=0.084）；但自然分布 plain acc 被压到 ≈0.19——类别加权/平衡采样的**召回↑、精度↓**权衡：稀有类预测偏多，macro-F1 仍偏弱。
- 条件化接收端 recon/PSNR 高于 noCSI（B5 vs B4），与旧观察一致；任务指标因共享头部而基本相同。
- 待 B6/B7/B8/Ours 与 B1/B2/B3 全量 CSV 后：汇总跨 SNR 均值±std，回填稿件 Table I/II，区分 accuracy / balanced_acc / macro-F1，并如实写召回-精度权衡。

## E1 全量跨 SNR 均值（2026-12-25 落盘，三种子 42/123/7）

汇总脚本：`D:\ace\falcon\summarize_results.ps1` → `results\E1_summary.csv`。std 为各 SNR 种子标准差的平均。

| method | accuracy | balanced_acc | macro-F1 | recon | PSNR | utility |
|---|---|---|---|---|---|---|
| B1_DeepJSCC | 0.259 | 0.709 | 0.220 | 0.387 | 2.48 | 0.297 |
| B2_SC_VAE | 0.284 | 0.757 | 0.254 | 0.436 | 2.46 | 0.329 |
| B3_GAN_SC | 0.050 | 0.310 | 0.068 | 0.156 | 0.10 | 0.081 |
| B4_noCSI | 0.194 | 0.675 | 0.185 | 0.407 | -8.61 | 0.258 |
| B5_FALCON | 0.194 | 0.676 | 0.185 | 0.588 | -6.99 | 0.312 |
| B6_Greedy | 0.195 | 0.676 | 0.185 | 0.588 | -6.98 | 0.313 |
| B7_DRL_only | 0.194 | 0.675 | 0.185 | 0.588 | -6.99 | 0.312 |
| B8_MPC_only | 0.195 | 0.676 | 0.185 | 0.588 | -6.98 | 0.313 |
| Ours | 0.194 | 0.675 | 0.185 | 0.588 | -6.99 | 0.312 |

### 必须如实写进稿件的判读（不得写成 Ours 胜出）
- **共享后端组（B4–B8/Ours）任务指标完全相同**：编码器骨干+任务头共享，分配策略只改变功率/带宽选择，不改头部输出；故 acc/bal/F1 逐方法一致（0.194/0.675/0.185）。分配策略的差异只体现在 recon/PSNR，且 B5–B8/Ours 的 recon/PSNR 几乎不可分辨（0.588 / -6.99）——**两时间尺度分配优势在当前骨架仍无实验支撑**，与评审 Major ②一致。
- **任务分类整体未收敛到强语义判别**：macro-F1 最高仅 B2=0.254；共享组 0.185；B3=0.068（≈随机，bal 0.31，plain acc 0.05 偏向少数类）。B1/B2 专用骨干 balanced_acc 较高（0.71/0.76）但 plain acc 低（0.26/0.28），仍是召回↑精度↓权衡。
- **Recon 与 PSNR 排序不一致**（评审 Major ③）：共享组 recon 最高 0.588 但 PSNR 为负 -6.99；B1/B2 recon 较低（0.39/0.44）PSNR 却为正 2.46。回填稿件前必须说明两者定义/归一化/聚合口径，不能互相替代。
- B3 recon 0.156/PSNR 0.10/util 0.081，三项都偏弱，任务头未有效训练；utility 与 recon 口径仍需复核。

## E2 消融跨 SNR 均值（复用 E1 Ours 骨干，三种子；A1–A4 已出）

| variant | recon | PSNR | utility | macro-F1 | balanced_acc |
|---|---|---|---|---|---|
| A1_noCSI | 0.407 | -8.60 | 0.258 | 0.185 | 0.676 |
| A2_noMPC | 0.588 | -6.99 | 0.312 | 0.185 | 0.675 |
| A3_noSaliency | 0.551 | -7.41 | 0.301 | 0.185 | 0.675 |
| A4_noDataConsistency | 0.015 | -13.40 | 0.140 | 0.185 | 0.675 |
| A5_fixedSteps | 0.465 | -9.59 | 0.275 | 0.184 | 0.675 |
| A6_rewardWeight | 0.588 | -6.99 | 0.312 | 0.185 | 0.675（**占位未实现**，与 Ours 完全相同，不能当消融结论） |
| A7_missText | 0.588 | -6.99 | 0.312 | 0.185 | 0.675 |
| Ours | 0.588 | -6.99 | 0.312 | 0.185 | 0.675 |

判读：A4 去数据一致性后重构几乎崩掉（recon 0.015/PSNR -13.40），是当前最清晰的消融信号；A1 去 CSI 次之；A3 去 saliency 轻微下降；A5 固定步数略低于 Ours（自适应步数有轻微增益）；A2 noMPC、A6 奖励权重、A7 去文本与 Ours 几乎不可分辨（两时间尺度分配、奖励权重、文本模态在当前骨架内均无区分度）。任务指标因共享头部逐变体相同。A6 为占位未实现，A7 无差异反映文本 BoW 贡献可忽略。

### A5 fixedSteps 崩溃修复（2026-12-25）
- 现象：E2 跑到 A5 时策略 Bernoulli mask_logits 全 NaN，evaluate exit 1。
- 根因：`reconstruct(snr_db=None)` 原先把固定步数设为 `self.steps=100`（前向长度），欠训练去噪器跑 100 步反向 DDPM 发散出 NaN，回灌奖励/状态导致策略 NaN。
- 改动（`receiver/diffusion_cond.py`）：固定步数改为自适应区间中点 `round((steps_lo+steps_hi)/2)=12`（封顶 100）；返回前 `nan_to_num` 守卫 NaN/Inf，避免发散回灌策略。
- 回归：pytest 25 项全绿；A5/A7 单种子 2-episode 冒烟 exit 0。
- 续跑脚本：`run_e2_resume.ps1`（只跑 A5/A6/A7/Ours + plots），复用 E1 Ours 骨干。
- 当前所有评测仍在训练 split，无独立 val/test；上述数字为 preliminary，不能作为语义通信有效性证据。

## 稿件回填（2026-12-25）

- `manuscript/main.tex`：Table I（E1 九方法，加 Bal.Acc 列，去掉 Ours 数字加粗）、Table II（Ours 逐 SNR mean±std，加 Bal.Acc 列）、Table III（E2 消融，A6† 占位脚注）已用上述 CSV 回填；§IV-A 任务头描述改为已接编码器 latent；结论/趋势条目改为保守口径；Follow-Up 第 1 条改为“部分已修复”。
- 编译：MiKTeX pdflatex 两遍，0 错误 / 0 undefined ref / 0 overfull hbox，5 页，`main.pdf` 401 KB。
- `FALCON_draft.md` 已同步三张表与观察条目。
- 汇总 CSV：`results\E1_summary.csv`、`results\E2_summary.csv`。
