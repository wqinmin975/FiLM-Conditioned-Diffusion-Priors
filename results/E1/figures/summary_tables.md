# Result summary (mean over SNR)

## accuracy

method | accuracy
-----------------
B1_DeepJSCC | 0.2585
B2_SC_VAE | 0.2837
B3_GAN_SC | 0.0498
B4_DM_DeepJSCC_noCSI | 0.194
B5_FALCON | 0.1943
B6_Greedy | 0.1952
B7_DRL_only | 0.1941
B8_MPC_only | 0.1951
Ours | 0.1941

## f1

method | f1
-----------
B1_DeepJSCC | 0.2202
B2_SC_VAE | 0.2537
B3_GAN_SC | 0.0678
B4_DM_DeepJSCC_noCSI | 0.1846
B5_FALCON | 0.1848
B6_Greedy | 0.1852
B7_DRL_only | 0.1846
B8_MPC_only | 0.1851
Ours | 0.1847

## psnr

method | psnr
-------------
B1_DeepJSCC | 2.4828
B2_SC_VAE | 2.464
B3_GAN_SC | 0.0957
B4_DM_DeepJSCC_noCSI | -8.6068
B5_FALCON | -6.9888
B6_Greedy | -6.9845
B7_DRL_only | -6.9878
B8_MPC_only | -6.9832
Ours | -6.9885

## recon

method | recon
--------------
B1_DeepJSCC | 0.3875
B2_SC_VAE | 0.4355
B3_GAN_SC | 0.1555
B4_DM_DeepJSCC_noCSI | 0.4066
B5_FALCON | 0.588
B6_Greedy | 0.5884
B7_DRL_only | 0.5878
B8_MPC_only | 0.5883
Ours | 0.5879

## semantic_utility

method | semantic_utility
-------------------------
B1_DeepJSCC | 0.2972
B2_SC_VAE | 0.3293
B3_GAN_SC | 0.0815
B4_DM_DeepJSCC_noCSI | 0.2578
B5_FALCON | 0.3124
B6_Greedy | 0.3131
B7_DRL_only | 0.3122
B8_MPC_only | 0.3131
Ours | 0.3122

## gflops

method | gflops
---------------
B1_DeepJSCC | 0.0003
B2_SC_VAE | 0.0003
B3_GAN_SC | 0.0003
B4_DM_DeepJSCC_noCSI | 0.0003
B5_FALCON | 0.0003
B6_Greedy | 0.0003
B7_DRL_only | 0.0003
B8_MPC_only | 0.0003
Ours | 0.0003

## latency_ms



## violation_rate

method | violation_rate
-----------------------
B1_DeepJSCC | 1.0
B2_SC_VAE | 1.0
B3_GAN_SC | 1.0
B4_DM_DeepJSCC_noCSI | 0.9986
B5_FALCON | 0.9986
B6_Greedy | 1.0
B7_DRL_only | 0.9981
B8_MPC_only | 1.0
Ours | 0.9986
