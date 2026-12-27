# E7 后续实验实现说明（Sec. VII 四类）

更新日期：2026-12-25。代码根：`C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\`。

## 一、已落地的代码改动

### 数据划分（评审致命项 1）
- `data.py`：新增 `_split_subset`，按种子确定性 70/15/15 切 train/val/test；
  `make_multimodal_datasets(..., split=...)` 对 image/text/ts 分别包 `Subset`。
- 遥测统计量仍只在 train 拟合、val/test 复用（`stats_path`），避免泄漏。
- `env.py` 从 `scenario.split` 读分划；`evaluate.py --split {train,val,test}`（默认 test）。

### 任务头诊断（Sec VII-1）
- `env.py`：`focal_gamma` 配置；`_task_loss` 在 gamma>0 时切 focal loss（带类别权重）。
- `metrics.py`：`confusion_matrix`、`focal_loss`；evaluate 跨 episode 累积混淆矩阵并导出逐类召回。
- `evaluate.py`：每个方法/SNR 输出 `recall_per_class` 与 `confusion_matrix` 到 `*_diagnostics.json`。
- 单测：`test_metrics.py`（cm/focal/subspace/mmd）、`test_data_split.py`（划分大小/不交/确定性）。

### 分配器验证（Sec VII-2）
- `env.py`：`stress.nonstationary`（Rician/Rayleigh/AWGN 轮转）、`stress.burst`（每 5 slot 突发到达）；
  `reward_overrides` 覆盖奖励权重，供敏感性扫描。
- 已上报：queue_len、energy、violation_rate、gflops、recon_latency_ms。
- **结构性缺口（未解决）**：p/b/c 目前只进入奖励与约束记账，未接入信道速率/SNR 与保留坐标选择，
  因此分配变体在当前表里重构/效用仍相同。需先把 p/b 接入 `R=b·log₂(1+γ)` 与坐标选择，消融才可分辨。

### 基线公平与理论实测（Sec VII-3/4）
- `metrics.py`：`subspace_mse`（range/null 子空间 MSE）、`mmd_rbf`（先验失配代理）、`empirical_kappa`（Prop.2 κ 经验代理 = ‖null 残差‖/‖η_R‖）。
- `env.py`：指标 `range_mse / null_mse / prior_mmd / kappa_proxy / recon_latency_ms`；`noise_norm≈√(r·σ²)·√B`。
- 估算 GFLOPs 沿用线性层形状统计；每重构时延用 `perf_counter` 计时。

### 本轮代码预改造（不依赖跑批）
- `data.py`：`make_batch` 携带各自数据集标签 `text_label` / `timeseries_label`；图像 side 由 `dim` 推断 `√(dim/3)`，不再硬编码 32。
- `evaluate.py`：指标键补 `kappa_proxy`。
- recon/PSNR 统一到编码器 latent 同一空间（稿件 Measurement 小节同步写明）。
- 配置注释：`image dim = side²·3`，64×64 对应 12288。
- 回归：`test_metrics / test_data_split / test_env / test_baselines / test_allocation` 共 16 项通过。

## 二、配置新增（`configs/scenario_uav.yaml`）
- 顶层 `split: train`；`training.focal_gamma: 0.0`；`stress: {nonstationary: false, burst: false}`。

## 三、跑批命令
```
# 训练（train 子集，单 seed 短程）
$env:PYTHONPATH=src
python -m lawn_semantic.train --configs configs --episodes 24 --slots 20 --output results/E7 --seeds 42

# held-out test 回测（自动读 results/E7/seed_42/checkpoint.pt）
python -m lawn_semantic.evaluate --configs configs --method Ours \
  --episodes 10 --slots 20 --output results/E7 --seeds 42 --split test

# 奖励权重敏感性示例
python -m lawn_semantic.evaluate ... --reward-override '{"lambda_b": 0.2}'
```

## 三-A、E7 实测（单 seed，24 episodes×20 slots，held-out test 子集，初步欠训练）

跨 SNR（−5→25 dB）Ours，test 子集：

| 指标 | −5 dB | 10 dB | 25 dB |
|---|---|---|---|
| Acc. | 0.045 | 0.047 | 0.043 |
| Bal.Acc | 0.274 | 0.290 | 0.279 |
| Macro-F1 | 0.062 | 0.064 | 0.059 |
| Recon | 0.394 | 0.610 | 0.610 |
| PSNR (dB) | −8.03 | −6.07 | −6.12 |
| Utility | 0.150 | 0.216 | 0.213 |
| range MSE | 5.21 | 3.62 | 3.61 |
| null MSE | 1.16 | 0.44 | 0.38 |
| prior MMD | 0.077 | 0.028 | 0.068 |
| 重构时延 (ms) | 36.4 | 9.1 | 4.0 |

判读（勿写成方法胜出）：
- 任务头在 held-out test 上仍未泛化：Acc≈0.045，低于多数类基线 0.671，F1≈0.06；与稿件保守结论一致。
- 重构质量随 SNR 上升；null MSE 与先验 MMD 随 SNR 下降；range MSE 仍 ~3.6，尚未收敛到 Prop.1 的 rσ² 量级（欠训练）。
- 时延随自适应步数下降。这些是单 seed 欠训练初步值，不进主对比表。

### 分配器前向链路接线（#42，已落地）
- `channel.transmit(..., power=p_frac)`：功率归一化分数进入噪声方差 σ²=σ²₀/p，输出有效 SNR `eff_snr_db`。
- `env.step`：带宽分数 `b_frac` 算可达速率 R=b·log₂(1+γ)，按速率比对把保留坐标数 k=round(ρ·d) 落到 saliency top-k（`kept_ratio`）；`c_frac` 传入接收机缩放反演步数。
- 条件向量改用有效 SNR/噪声方差；`kept_ratio` 回写 PPO 状态。
- 新指标：`eff_snr`、`kept_ratio`、`rate`。回归测试 `test_allocation_wiring.py` 守 p→eff_snr、b→kept_ratio/rate 单调；全量 33 项通过。
- 探针（单步随机策略，勿入表）：满分配 vs 0.2 分配，eff_snr 10.0→3.0 dB、kept_ratio 0.83→0.16、PSNR 2.24→1.31，接线确实生效。

## 三-B、新真实数据集接入（2026-12-26）

### UWB Bregar（`E:\data\uwb_bregar\data_set\raw_data`）
- 后端 `UwbBregarDataset`（data.py）：CSV 前 26 列为固定字段，第 26 列起为 1016 抽头复数 CIR；特征 = CIR 幅度均匀降采样（`cir_bins`，默认 24）+ 标量（RANGE/RSS/FP_INDEX/CIR_POWER/STDEV_NOISE/RXPACC）z-score；标签 NLOS=1 / LOS=0。
- 工厂时序槽新增 `uwb_bregar` 后端；配置项 `root / max_samples / cir_bins / stats_path`；train 拟合归一化统计并持久化，val/test 复用防泄漏。
- 冒烟（max_samples=2000，dim=32）：len 2000，LOS/NLOS 1015/985，特征无 NaN；env 前向 + 重构指标跑通（recon/PSNR 低系随机欠训练，不进表）。
- 单测 `tests/test_data_uwb.py`：复数 tap 解析、幅度降采样、数据集加载/统计复用；全量 36 项通过。
- 复现：`dataset.timeseries.backend=uwb_bregar`，root 指向 `.../raw_data`。

### Miluv（`E:\data\miluv`，暂缓）
- 现状：仅多 GB `.zip`，内部 ROS `.bag` + JPEG 帧序列；本机 `rosbag/bagpy/rosbag2` 均未安装，Windows 无 ROS 工具链，bag 解析阻塞。
- 可行退路：不依赖 bag 时只能取包内 JPEG 帧作图像模态；UWB/位姿/IMU 需 Linux ROS 环境另行解析。

## 三-C、划分漏洞修复与 E9 held-out 实测（2026-12-26）

### 划分变量遮蔽 bug（评审致命项 1，已修复）
- **现象**：`make_multimodal_datasets` 时序分支内 `split = ts_cfg.get("split", "train")` 把外层 `split` 局部变量覆盖为 `"train"`，导致第 943 行对 image/text/ts 包 `Subset` 时，val/test 也切到 train 片段。实测修复前：image train/val/test 长度全 = 4529，三集索引两两全重叠，held-out 未隔离。
- **修复**：时序分支改用局部 `ts_split`，不再覆盖外层 `split`；image/text 沿用外层 `split` 切内部子集。
- **回归测试**：`test_data_split.py::test_factory_split_disjoint_no_shadowing` 用 synthetic 后端走工厂全链路，断言 train/val/test 索引互不重叠且 train 为最大片段。
- 修复后实测（synthetic 后端口径，真实后端同路径）：image 4529/970/972、text 47144/10102/10103、ts 392/84/85，train∩test 全为 0。
- **E8 作废**：系修复前跑出，回测落在 train 子集，数字不得回填主对比表。

### E9 实测（单 seed 12ep×15 slots，真正不相交 test 切片，欠训练初步值）
后端 VisDrone 图像 / SST-2 文本 / UAV 遥测时序；`results/E9/Ours.csv`。

| 指标 | −5 dB | 0 dB | 10 dB | 20 dB | 25 dB |
|---|---|---|---|---|---|
| Acc. | 0.019 | 0.020 | 0.018 | 0.020 | 0.020 |
| Bal.Acc | 0.115 | 0.129 | 0.117 | 0.120 | 0.134 |
| Macro-F1 | 0.021 | 0.022 | 0.021 | 0.022 | 0.024 |
| Recon | 0.000 | 0.000 | 0.260 | 0.350 | 0.302 |
| PSNR (dB) | −11.49 | −5.42 | −2.43 | −1.75 | −2.03 |
| range MSE | 5.4e17 | 3.11 | 1.72 | 1.15 | 1.12 |
| null MSE | 7.0e31 | 0.506 | 0.565 | 0.375 | 0.490 |
| kappa_proxy | 0.091 | 0.524 | 1.490 | 4.465 | 8.659 |
| eff_snr (dB) | −10.82 | −5.74 | 3.95 | 14.06 | 18.63 |
| kept_ratio | 0.165 | 0.165 | 0.180 | 0.205 | 0.214 |
| rate | 0.036 | 0.095 | 0.496 | 1.255 | 1.666 |

判读（勿写成方法胜出）：
- **任务头 held-out 仍不泛化**：Acc≈0.02、F1≈0.02，多数类（class 3）逐类召回恒为 0，混淆矩阵塌缩到 2/6/8/9；与稿件"分类效用留 future work"的保守定位一致。
- **分配前向接线在 held-out 上成立**：eff_snr、kept_ratio、rate 随 SNR 单调上升，p/b 确实进入前向链路。
- **重构质量随 SNR 上升**（0→0.35），但低于污染的 E8 峰值；−5 dB 出现数值爆炸（range/null MSE 1e17/1e31、kappa 1.9e13），需在低 SNR 加数值保护。
- **训练动态疑点**：in-training task_loss 2.26→1.52 下降，但 recon_loss 2.47→3.50 不降反升，recon 原始重构目标未被有效驱动（待查 receiver 是否联合优化、损失口径）；prior_loss 恒 0（`prior_weight=0`，配置如此）。
- 全为单 seed 欠训练值，不进主对比表；显著性/多 seed 延后。

## 四、尚未完成（受结构性缺口/机器约束）
- 全量多种子（5–10）训练 + 显著性检验；等化基线参数/轮次/步数；能耗与 CPU 时间；重建样例/失败案例；B3 训练曲线排查。
- 待全量重跑确认分配/消融指标可区分；剩余物理建模：带宽尚未进入噪声项（仅进速率/坐标数）；P_max 为 dBm 却按线性归一化，单位待统一。

## 五、测试状态
- 新增/更新单测通过；既有 `test_env.py`、`test_metrics.py` 通过。当前全量套件 **37 passed**（含划分不交回归、UWB 后端、分配接线）。

## 三-D、低 SNR 爆炸修复 + 重构不收敛诊断 + 实验闭环脚手架（2026-12-26）

### #45 低 SNR 数值爆炸（已修复，全档位验证有限）
- 反向采样每步对 ε、z0_hat、z 做截断（ε∈[−5,5]，z0_hat/z∈[−10,10]），末尾 `nan_to_num` 后再 clamp（`receiver/diffusion_cond.py`）。
- κ 噪声范数改为 √(r·σ²)（去掉误乘的 √B），`kappa_proxy` 封顶 1e3（`env.py`）。
- 验证（E11 短程，held-out test，−5→25 dB）：无 inf、无 >1e6；range_mse 12.38→0.68 随 SNR 下降。旧 E9 的 1e17/1e31/1e13 爆炸已不复现。

### #46 recon_loss 不收敛（诊断为欠训练，代码路径正确，未在本机解出）
- 已修两层根因：① 去噪器唯一监督本应是 DDPM 噪声预测损失，旧 `prior_weight=0.0` 将其关闭；现 `prior_weight=0.3`，`prior_loss(z0, c)` 条件感知，`_semantic_step` 把条件向量 c 传入。② 合作编码器 latent 未标准化（实测 std 0.07、47% ReLU 置零）；`CooperativeEncoder` 输出加 `LayerNorm`，z 实测 mean≈0、std 0.999、区间 [−0.95, 4.10]。
- 梯度链路核查：单次 step 后接收机 9 个参数梯度全部非零（无断链）。E10/E11 短程（12ep×12 slots）：prior_loss 1.07→0.88 缓降，task_loss 2.30→1.43，acc 0.096→0.486（train 子集）；recon_loss 在 2.0–3.2 波动、recon 分数仍 clamp 到 0。
- **判读（勿写成已收敛）**：扩散接收机需更长优化；端到端 recon MSE 经随机反向采样链、方差大、信号弱；且接收机只观测秩 r=16 的 range 坐标，null 半维需先验 hallucinate，全维 recon 天然被上限封顶。range_mse 才是可观测可收敛项。真正收敛需全量跑批（#50），本机 CPU/1.1GB 内存不具备长训条件。

### 实验闭环脚手架（#47/#48/#49/#50，代码就绪，全量跑批待启）
- **开销测量（#48）**：`metrics.count_trainable_params / forward_latency_ms`；`env.benchmark_overhead()` 出编码器/接收机参数、GFLOPs、CPU 前向时延；进入评测 CSV 与 report。等化审计（同 latent_dim/hidden，3 次重复）：Ours 271.9k、B1 278.1k、B2 279.1k、B3 284.4k、分配变体 271.9k；接收机参数恒 46.9k。
- **显著性（#50）**：新模块 `significance.py`——SNR 配对与种子级两套配对；配对 t 检验，样本不足/退化回退 Mann-Whitney U；Holm 步降 FWER 校正；NaN/inf p 值归一为 None（未达显著）。`evaluate.py` 写逐种子 `{Method}_seed{seed}.csv`，多种子同时写规范名 `{Method}.csv`（=聚合均值±std）。
- **样例/失败/κ/条件化收益（#49）**：`evaluate --export-samples N` 每 SNR 导出最差/最好 N 条 z、ẑ 潜向量到诊断 JSON；`--drop-csi-inference` 仅推理期把条件置零（保留训练好的接收机），与正常评测差值即条件化收益；`report.py` 汇总开销、条件化增益（recon/psnr/acc/range_mse）与各基线显著性；`plots.py` 补 kappa_proxy/range_mse/null_mse/prior_mmd/接收机时延曲线。
- **跑批驱动（#47/#50）**：`scripts/run_campaign.ps1`——逐方法同一 episodes/slots/seeds/LR 训练→held-out 评测→Ours 条件化增益评测→种子级显著性报告。
- 冒烟（E11，单 seed 短程，非稿件数字）：条件化收益 psnr +0.30 dB（p=0.0009），recon 双 0（欠训练），acc/range_mse 无显著差；report.json 结构正确。

### 待办（全量跑批前不得回填稿件）
- 5–10 seed 训练（含接收机足够长优化）→  held-out 评测 → report 出均值±std、Holm 校正后显著性；B3 GAN 训练曲线排查；图像级重建样例（现仅潜向量，无解码器到图像）；带宽进噪声项、dBm/线性功率单位统一。

