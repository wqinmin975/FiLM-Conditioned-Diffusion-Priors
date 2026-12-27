# FALCON: A Diffusion Model-Empowered Semantic Communication Framework for Low-Altitude Wireless Networks

> 修订初稿（**初步实现 / preliminary**）。数字来自 `results/E1` 三种子实测；任务分类与分配器消融尚未验证，文中不宣称对应优势。LaTeX 源 `main.tex`，编译稿 `main.pdf`。

## Abstract

We present a preliminary implementation of FALCON, a diffusion-empowered semantic communication framework for low-altitude UAV networks that couples a cooperative multimodal encoder, a channel-conditioned diffusion receiver with range–null latent decomposition, and a two-timescale allocator (outer MPC planner + inner hybrid-action PPO). The receiver synthesizes the untransmitted null component from a conditioned prior and projects the transmitted range component back to the received observation after each reverse step. Under explicit assumptions we derive a semantic rate–distortion lower bound and an orthogonal-subspace reconstruction error bound separating range channel noise from null-subspace prior mismatch and noise amplification; the conditioning-reduction claim is proved only under an additional KL-minimization assumption, otherwise heuristic. Evaluation on real aerial/text data over −5 to 25 dB with three seeds shows only that reconstruction and the reconstruction-dominated utility improve with SNR, and that the conditioned receiver beats an unconditional no-CSI variant. The task head has not converged and the allocator advantage is not yet evidenced. Results are an initial-scale engineering report, not a comparative validation.

## 1. Introduction

LAWN links are intermittent (Rician/Rayleigh, Doppler, CSI error), on-board resources are constrained, and utility is semantic. Conventional separated source–channel coding ignores task redundancy. Two problems motivate FALCON: (i) discarded latent has no receiver-side learned recovery; (ii) allocation is decoupled from encoder/receiver.

**Maturity note.** Encoder, conditioned receiver and allocator are implemented; bounds are stated with explicit assumptions; the task classifier, allocator comparison and baseline efficiency study are not conclusive yet (Sec. 7).

**Preliminary contributions**
- Multimodal encoder fusing image/text/telemetry, saliency gate by task-utility contribution.
- Channel-conditioned range–null diffusion receiver, FiLM modulation, range data consistency.
- Two-timescale allocation design (MPC ceilings + hybrid PPO); empirical advantage **not yet established**.
- Rate–distortion and reconstruction-error analysis with explicit assumptions, separating proved bounds from heuristic statements.

## 2. Related Work

- **DeepJSCC / DeepSC:** direct source-to-channel mapping, task-oriented semantic features; our reconstruction baselines.
- **Generative semantic:** VAE-regularized latent; GAN distribution matching; one-shot decoder vs FALCON iterative conditioned prior.
- **Diffusion in communication:** model source/channel statistics, synthesize missing samples; FALCON fills the null subspace with range-null consistency and SNR-adaptive steps.
- **Allocation in semantic/UAV networks:** MPC recursive feasibility; PPO hybrid policies; UAV LoS/NLoS, Rician/Rayleigh, Doppler. Empirical comparison left to follow-up.

## 3. System Model

### 3.1 Notation and Scenario
$N=4$ UAVs, $M=3$ modalities. $x_{n,m}$ source, $z_{n,m}=E_\theta(x_{n,m})\in\mathbb R^d$ encoder latent, $y_{n,m,t}$ received signal, $\tilde z_{n,m}$ receiver latent estimate, $h_{n,m,t}$ channel, $\eta_{n,m,t}$ noise. Batch $B=64$.

### 3.2 Channel
$$y_{n,m,t}=h_{n,m,t}s_{n,m,t}+\eta_{n,m,t},\quad \eta\sim\mathcal{CN}(0,\sigma^2),\qquad \gamma_{n,m,t}=\frac{p_{n,m,t}|h|^2}{\sigma^2}.$$
Rician LoS ($K=3$), Rayleigh NLoS, AWGN; OFDM 64-FFT, 15 kHz, QPSK; CSI error std 0.05; condition dropout in training.

Condition vector (8 entries):
$$\mathbf c=[\hat h,\ \gamma,\ \sigma^2,\ \mathrm{onehot}(\mathrm{type})_{1:3},\ \|\hat h-h\|,\ \nu].$$
$\|\hat h-h\|$ is an oracle quantity used only in evaluation; the deployed receiver uses pilot estimate $\hat h$ (true $h$ unavailable).

### 3.3 Semantic Utility
$$U_s(\tilde x;\tau)=\alpha U_{\mathrm{task}}(\tilde x)+\beta U_{\mathrm{recon}}(\tilde x),\quad \alpha+\beta=1,$$
$\alpha=0.7$, $\beta=0.3$. $U_{\mathrm{task}}$ is task success (classification accuracy here); $U_{\mathrm{recon}}=1-D$, $D$ normalized feature MSE. Since the classifier is not converged, $U_{\mathrm{task}}$ is near-constant across SNR; measured $U_s$ is driven mainly by the $\beta$ reconstruction term.

### 3.4 Allocation Variables and Constraints
$p,b,k,c$ power/bandwidth/feature budget/compute; $q^{(j)}\in\{0,1\}$ keep mask; $Q$ queue, $e$ energy, $T$ delay.
$$\max \mathbb E\!\left[\sum_{n,m}U_s\mid\mathbf g_t\right]$$
s.t.
$$\sum p\le P_{\max},\ \sum b\le B_{\max},\ \sum_m c\le C_{\mathrm{UAV},n},\ \gamma\ge\gamma_{\min},$$
$$0\le k\le K_{\max},\ T\le T_{\max},\ e\le E_{\mathrm{batt},n},\ p,b,c\ge0,\ q^{(j)}\in\{0,1\}.$$
Budgets: $P_{\max}=27$ dBm, $B_{\max}=10$ MHz, $C_{\mathrm{UAV}}=50$ GFLOPs, $T_{\max}=200$ ms, $e_0=100$, $\gamma_{\min}=0$ dB.

MPC horizon $H=8$, linear proxy, integer mask relaxed to simplex, outputs ceilings. PPO 12-state → discrete mask + 3 continuous actions; 128-unit hidden; clip 0.2, 4 epochs, minibatch 64, ent 0.01, vf 0.5, max-grad 0.5, actor lr 3e-4, critic lr 1e-3, γ 0.99, GAE 0.95, init log-std −1.0.

## 4. Proposed FALCON

### 4.1 Encoder and Saliency
Modality heads fuse to $z\in\mathbb R^d$ ($d=32$); soft saliency mask from $|z|$, top-$k$ hardening at test. **Known defect:** the task head currently reads the receiver latent, not the encoder latent (to repair, Sec. 7).

### 4.2 Conditioned Diffusion Receiver
Rank-$r$ ($r=16$) projection: $z_R=P_Rz$ transmitted, $z_N=P_Nz$ null. FiLM: $\mathrm{FiLM}(z,\mathbf c)=\gamma(\mathbf c)\odot z+\beta(\mathbf c)$. Reverse from Gaussian noise; range data consistency each step; steps 20 at −5 dB, 5 at 25 dB.

### 4.3 Two-Timescale Allocation
MPC ceilings; PPO reward
$$r_t=\sum U_s-\lambda_P\sum p-\lambda_B\sum b-\lambda_C\sum c-\lambda_Q\sum Q-\lambda_T[T-T_{\max}]^+-\lambda_V\,\mathrm{Violation},$$
$\lambda_P=\lambda_B=0.05,\lambda_C=0.02,\lambda_Q=0.10,\lambda_T=0.08,\lambda_V=0.20$.

## 5. Theoretical Analysis

### 5.1 Assumptions
- **(A1)** Markov chain $X\to Z\to Z_R\to Z_N\to\tilde Z$; $\tilde Z_N$ generated from $p_\theta(z_N\mid z_R,\mathbf c)$, conditionally independent of $X$ given $(Z_R,\mathbf c)$.
- **(A2)** $A$ has orthonormal rows ($AA^\top=I_r$) for the range bound; general case noted.
- **(A3)** $\eta_R$ zero-mean, covariance $\sigma^2 I_r$.
- **(A4)** Conditioned prior minimizes KL to empirical conditional; required only for the conditioning-benefit claim.

### 5.2 Rate–Distortion
$R(D)=\inf_{p(z\mid x):\mathbb Ed\le D}I(X;Z)$. Data processing: $I(X;\tilde X)\le I(X;Z)$; retaining $I_0=I(X;\tilde X)$ requires $I(X;Z)\ge I_0$. Under (A1):
$$I(X;\tilde Z)\le I(X;P_RZ)+I(X;Z_N\mid P_RZ),$$
range term bounded by rank-$r$ MIMO capacity $I(X;Z_R)\le r\log_2(1+P_R/(r\sigma^2))$; null term only from the prior.

### 5.3 Reconstruction Bound
Orthogonality:
$$\mathbb E\|\tilde Z-Z\|^2=\mathbb E\|\tilde Z_R-Z_R\|^2+\mathbb E\|\tilde Z_N-Z_N\|^2.$$

**Prop. 1 (range error).** Under (A2)–(A3), $\tilde Z_R-Z_R=A^\top\eta_R$, $\|\tilde Z_R-Z_R\|=\|\eta_R\|$. General non-orthonormal $A$: error is $A^\dagger\eta_R$, bound $\|A^\dagger\eta_R\|$.

**Prop. 2 (null bound).** Exist $\varepsilon_{\mathrm{prior}}(\theta,\mathbf c)\ge0$, $\kappa(\gamma)\ge1$:
$$\|\tilde Z_N-Z_N^*\|\le\varepsilon_{\mathrm{prior}}+\kappa(\gamma)\|\eta_R\|.$$
$\varepsilon_{\mathrm{prior}}$ = TV/MMD to empirical null conditional; $\kappa$ = denoiser noise sensitivity; split prior-mean deviation vs sample fluctuation; triangle inequality.

**Prop. 3 (total MSE).** Expectation over $(X,\eta)$:
$$\mathbb E\|\tilde Z-Z\|^2\le r\sigma^2+\mathbb E[\varepsilon_{\mathrm{prior}}^2]+\mathbb E[\kappa^2(\gamma)r\sigma^2]+2\mathbb E[\varepsilon_{\mathrm{prior}}\kappa(\gamma)\|\eta_R\|].$$
Cross-term is a joint expectation; $\varepsilon_{\mathrm{prior}}$ and $\eta_R$ are not assumed independent.

**Conditioning benefit (under A4).** $\mathbb E\,\varepsilon_{\mathrm{prior}}(\theta,\mathbf c)\le\mathbb E\,\varepsilon_{\mathrm{prior}}(\theta,\varnothing)$. Without (A4), conditional-entropy inequality alone does not imply smaller mismatch; benefit is heuristic/empirical.

**Proven vs heuristic:** Props. 1–3 are algebraic bounds under (A1)–(A3); conditioning inequality is a proposition under (A4); monotonicity of $U_s$ in information/SNR is a heuristic lower-envelope statement.

## 6. Simulation Evaluation

### 6.1 Setup
CPU-only: Python 3.12, PyTorch 2.14.1+cpu, TorchVision 0.29.1+cpu, 12 cores, 16 GB. Image: VisDrone2019-DET train (6,471, 10 classes, cached); text: SST-2 binary, BoW 256 buckets; telemetry: sample flight-log CSV, 32-step window, stride 16, train statistics. Images resized $32\times32\times3$ (small aerial objects largely lost). Seeds {42,123,7}; train 200×50, eval 20×50; SNR {−5,0,5,10,15,20,25} dB.

**Task caveat.** VisDrone is detection; repurposed to image-level dominant-class classification. SST-2 binary sentiment; telemetry flight-phase. No held-out val/test split in this run; numbers are on the training split, not generalization estimates.

### 6.2 Baselines

| ID | Method |
|---|---|
| B1 | DeepJSCC deep joint source–channel coding |
| B2 | SC-VAE VAE-based semantic communication |
| B3 | GAN-SC GAN-based generative semantic communication |
| B4 | Unconditional diffusion receiver, no CSI condition |
| B5 | FALCON-style multimodal diffusion receiver |
| B6 | Greedy channel-quality-proportional allocation |
| B7 | DRL-only inner policy without outer MPC |
| B8 | MPC-only outer plan without inner DRL |

### 6.3 Results
VisDrone imbalance: class 3 = 67.1%, class 0 = 22.0%, five classes <1.2% (two <0.1%). Majority classifier: acc 0.671, macro-F1 ≈ 0.10. Report accuracy with balanced accuracy and macro-F1. Class-weighted CE + balanced sampling lower natural-distribution accuracy while raising balanced accuracy; macro-F1 remains the weaker task indicator.

**Table 1. Main comparison, mean over SNR sweep (three seeds).**

| Method | Acc. | Bal. Acc. | F1 | Recon. | Utility | PSNR |
|---|---|---|---|---|---|---|
| B1 DeepJSCC | .259 | .709 | .220 | .387 | .297 | 2.48 |
| B2 SC-VAE | .284 | .757 | .254 | .436 | .329 | 2.46 |
| B3 GAN-SC | .050 | .310 | .068 | .156 | .081 | 0.10 |
| B4 Uncond. noCSI | .194 | .675 | .185 | .407 | .258 | −8.61 |
| B5 FALCON-style | .194 | .676 | .185 | .588 | .312 | −6.99 |
| B6 Greedy | .195 | .676 | .185 | .588 | .313 | −6.98 |
| B7 DRL-only | .194 | .675 | .185 | .588 | .312 | −6.99 |
| B8 MPC-only | .195 | .676 | .185 | .588 | .313 | −6.98 |
| Ours | .194 | .675 | .185 | .588 | .312 | −6.99 |

**Table 2. Proposed method, mean(std) over three seeds; PSNR in dB.**

| SNR | Acc. | Bal. Acc. | F1 | Recon. | Utility | PSNR |
|---|---|---|---|---|---|---|
| −5 | .194(.005) | .676(.018) | .185(.019) | .414(.164) | .260(.051) | −8.59(.40) |
| 0 | .194(.004) | .674(.019) | .185(.018) | .548(.133) | .300(.042) | −7.45(.48) |
| 5 | .194(.005) | .676(.020) | .185(.019) | .603(.118) | .317(.038) | −6.88(.53) |
| 10 | .193(.005) | .674(.019) | .183(.018) | .629(.109) | .324(.035) | −6.60(.54) |
| 15 | .194(.004) | .676(.017) | .186(.017) | .639(.106) | .328(.033) | −6.49(.55) |
| 20 | .194(.005) | .675(.018) | .184(.018) | .642(.104) | .329(.034) | −6.44(.55) |
| 25 | .194(.004) | .676(.016) | .185(.015) | .641(.103) | .328(.033) | −6.47(.53) |

**Table 3. Receiver/allocation ablation, mean over SNR sweep (three seeds, shared Ours backbone).**

| Variant | Recon. | PSNR | Utility | F1 |
|---|---|---|---|---|
| A1 noCSI | .407 | −8.61 | .258 | .185 |
| A2 noMPC | .588 | −6.99 | .312 | .185 |
| A3 noSaliency | .551 | −7.41 | .301 | .185 |
| A4 noDataConsist. | .015 | −13.40 | .140 | .185 |
| A5 fixedSteps | .465 | −9.59 | .275 | .184 |
| A6 rewardWeight† | .588 | −6.99 | .312 | .185 |
| A7 missText | .588 | −6.99 | .312 | .185 |
| Ours | .588 | −6.99 | .312 | .185 |

† Reward-weight sensitivity is not yet swept; this row reuses Ours and is not a valid ablation point.

**Scoped observations**
- Recon and utility rise with SNR; latent-space PSNR remains negative across the sweep; non-negligible seed std on recon/PSNR indicates unstable receiver training.
- Conditioned receiver beats unconditional B4 (recon 0.588 vs 0.407, PSNR −6.99 vs −8.61 dB) — consistent with, but not proving, the conditioning benefit.
- Task head not a strong discriminator: shared group macro-F1 0.185, best B2 0.254, B3 near random 0.068. Utility trend is reconstruction-dominated, not semantic-task superiority.
- Allocation variants B5/B6/B7/B8/Ours are close; no MPC–PPO advantage evidenced.
- Recon and PSNR do not rank alike: B1/B2 have positive PSNR (2.46–2.48 dB) but lower recon; the two metrics are not interchangeable. Null-subspace recovery is not yet isolated.

### 6.4 Definitions and Fairness Caveats
$D$ = normalized feature MSE (denominator source energy + constant); $U_{\mathrm{recon}}=1-D$, clipped [0,1]. PSNR in latent/feature space; negative when MSE exceeds signal variance (e.g. −5 dB). Recon and PSNR need not rank alike: Recon averages normalized distortion across modalities; PSNR is a log ratio sensitive to high-energy subspace. Current comparison does not yet equalize latent dim, params, epochs or inference steps; FLOPs/latency/energy/step cost and range/null MSE + prior-mismatch proxies are follow-up items.

## 7. Required Follow-Up Experiments

1. **Repair task head.** Head on encoder latent (or encoder auxiliary + receiver head); class-weighted CE / balanced sampling / focal loss; balanced accuracy, per-class recall, confusion matrix, macro-F1 CI, per-modality metrics. Until repaired, task classification is a preliminary failure case and cannot support semantic-communication claims.
2. **Validate allocator.** 5–10 seeds mean±std + significance; non-stationary channel, battery depletion, queue backlog, delay violation, burst traffic; constraint satisfaction, queue, energy, delay-violation, training curves; reward-weight sensitivity; MPC/PPO overhead. If no difference, weaken the two-timescale claim to system integration with preliminary ablation.
3. **Fair baseline comparison.** Equalize latent dim/budget/params/epochs/steps; report FLOPs, latency, energy, CPU time; B4 same epochs/hyperparameters; reconstruction visuals and failure cases; range/null MSE and prior-mismatch proxy to verify Props. 1–3.
4. **Theory verification.** Calibrate $\kappa(\gamma)$, $\varepsilon_{\mathrm{prior}}$; confirm conditioning gap on a held-out test split.

## 8. Conclusion

Preliminary FALCON design: multimodal encoder, channel-conditioned range–null diffusion receiver, two-timescale MPC–PPO allocator under a shared utility. Bounds separate channel noise, prior mismatch and noise amplification under stated assumptions, with proved vs heuristic distinguished. Initial CPU-scale evaluation shows SNR-driven reconstruction improvement and a reconstruction gap over no-CSI; task classification remains at majority level and the allocator advantage is unproved. Next stage: task-head repair, statistical allocator comparison, fair resource-balanced baselines, empirical bound verification.

## References

1. E. Bourtsoulatze, D. B. Kurka, D. Gündüz, Deep joint source–channel coding for wireless images, *IEEE Trans. Commun.*, 2020.
2. H. Xie, Z. Qin, G. Y. Li, B.-H. Juang, Deep learning-enabled semantic communication systems, *IEEE Trans. Signal Process.*, 2021.
3. H. Yan, Z. Qin, Y. Zhang, VAE-based semantic communication for wireless networks, *Proc. IEEE GLOBECOM*, 2022.
4. Y. Hu, J. Xu, Y. Cui, GAN-powered generative semantic communication, *Proc. IEEE ICC*, 2023.
5. J. Ho, A. Jain, P. Abbeel, Denoising diffusion probabilistic models, *NeurIPS*, 2020.
6. J. M. Maciejowski, *Predictive Control with Constraints*, Prentice Hall, 2002.
7. J. Schulman et al., Proximal policy optimization, arXiv:1707.06347, 2017.
8. 3GPP TR 36.777, Study on air-to-air interface for UAVs, 2018.
9. X. Zhu et al., Vision meets drones: A challenge, arXiv:1804.07437, 2018.
