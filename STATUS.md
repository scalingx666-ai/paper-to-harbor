# 46 篇论文 → 逐篇状态

目标：`papers.csv` 里每一篇都对应一道 Harbor 任务。本文件是进度台账，三张表覆盖全部 46 行，每篇只出现一次。"只差一次取数"写的是缺哪个具体文件；"阻塞"写的是这一篇为什么还不能变成可离线判定的题。

验收口径写在 `TASK_ANATOMY.md`：instruction 提研究问题（论文的 idea），solution 用作者开源的整套代码，verifier 对论文/仓库发布的参考数值。11 道题里 9 道已合规：`pydeseq2-deseq2-parity`、`harmonypy-harmony2-parity`、`nlsdeconv-seqfish-nnls`、`proteingym-taxon-transfer`、`proteingym-assay-size-bias`、`profiling-braycurtis-errors`、`profilers-auprc-detection`、`spatialprompt-benchmark-ranking`、`celltypist-ortholog-asymmetry`。剩 `graphst-layer-spatial-coherence`、`deepst-cortical-depth-axis` 两道阻塞：缺全表达矩阵与冻结训练产物（见 `TASK_ANATOMY.md` 待办列）。

## 已交付（9 篇论文 / 11 道题）

| id | 论文 | 任务 | 数据来源 |
|---|---|---|---|
| 13 | NLSDeconv: cell-type deconvolution for spatial transcriptomics (Bioinformatics 2025) | `nlsdeconv-seqfish-nnls` | 仓库自带 seqFISH+ 示例 |
| 17 | SpatialPrompt: spot deconvolution and domain identification (PMC 2024) | `spatialprompt-benchmark-ranking` | `Figure2DLPFC_benchamark_results.xlsx` 的两个 sheet |
| 23 | ProteinGym: benchmarks for protein fitness prediction and design (NeurIPS D&B 2023) | `proteingym-taxon-transfer`、`proteingym-assay-size-bias` | Spearman DMS-level 表（两次切片） |
| 29 | Challenges in benchmarking metagenomic profilers (Nature Methods 2020) | `profiling-braycurtis-errors`、`profilers-auprc-detection`（复现型） | 仓库 R 脚本 + notebook；`profiling_results_table_All.txt`、`D_M_K_m_Raw_AbdTable_1225.txt` |
| 35 | GraphST (Nature Communications 2023) | `graphst-layer-spatial-coherence` **阻塞，未合规** | 现有题面仅 metadata 七列；复现需 h5 全表达矩阵 + torch 训练 domain 标签，仓库无冻结 ARI 表 |
| 39 | DeepST (Nucleic Acids Research 2022) | `deepst-cortical-depth-axis` **阻塞，未合规** | 现有题面仅 metadata 六列；复现需 12 切片全表达矩阵（261 MB）+ 训练 domain 标签，Results 仅 PDF |
| 43 | Cross-tissue immune cell analysis reveals tissue-specific features in humans (Science 2022) | `celltypist-ortholog-asymmetry` | 仓库自带 Ensembl105 人-鼠同源表 |
| 45 | PyDESeq2: a python package for bulk RNA-seq differential expression analysis (Bioinformatics 2023) | `pydeseq2-deseq2-parity`（复现型） | `datasets/synthetic` + `tests/data` 的 R DESeq2 输出 |

## 只差一次取数（13 篇）

| id | 论文 | 需要什么 |
|---|---|---|
| 01 | PaperBench: Evaluating AI's Ability to Replicate AI Research (2025) | `data/papers/*/rubric.json` 与 `grading/expected_result.json` 都在仓库内 |
| 18 | Spotless: reproducible pipeline for deconvolution benchmarking (2023) | 数据托管在 Zenodo，需下载后裁剪 |
| 19 | FlashDeconv: atlas-scale spatial deconvolution via sketching (2025) | 仓库无小样例，按其教程生成一个小规模输入 |
| 26 | sc-OTGM: perturbation modelling by optimal transport on Gaussian mixtures (2024) | 仓库仅 requirements，数据在 Zenodo |
| 27 | Causal differential networks for perturbation target identification (2024) | `data/test_240.csv`（51 KB）与 `data/sciplex.csv` 在仓库内，但两者只是 `.npy` 清单，`.npy` 本身不在仓库 |
| 30 | MIME: benchmarking microbe detection tools on RNA-seq (2023) | 仓库无 CSV，需从其 figshare/Zenodo 取结果表 |
| 31 | Evaluation of computational phage detection tools for metagenomes (2023) | 答案表随论文补充材料发布 |
| 32 | The META tool: metagenomic analyses across platforms and classifiers (2022) | `example_output/*.parsed_kraken_dir`（84 KB）等评测输出在仓库内 |
| 33 | Deep learning and alignment of spatially resolved single-cell transcriptomes with Tangram (2021) | `data/test_ad_sc.h5ad`、`test_ad_sp.h5ad` 与 tests 里冻结的断言都在仓库内，可做成复现型题 |
| 37 | Extending and improving metagenomic taxonomic profiling with uncharacterized species using MetaPhlAn 4 (2023) | 标记基因库公开但很大，需裁剪出小表 |
| 40 | Cell2location maps fine-grained cell types in spatial transcriptomics (2022) | 参考与 Visium 数据托管在仓库外 |
| 41 | Predicting transcriptional outcomes of novel multigene perturbations with GEARS (2023) | Norman 数据集公开，需下载并训练 |
| 42 | Unsupervised removal of systematic background noise from droplet-based single-cell experiments using CellBender (2023) | 10x 小测试集在文档中给出 |

## 阻塞：缺可离线判定的公开产物（24 篇）

| id | 论文 | 阻塞原因 |
|---|---|---|
| 02 | PaperBenchX: Can AI Reproduce Science Across Disciplines? (2026) | 只有任务列表，无公开 rubric/判定产物 |
| 03 | BioCoder: A Benchmark for Bioinformatics Code Generation (2023) | 代码链接不可解析；任务是函数级代码生成，不是分析复现 |
| 04 | ProteinBench: A Holistic Evaluation of Protein Foundation Models (2024) | 只有 taxonomy，没有随仓库发布的结果表 |
| 05 | HelixFold3: Biomolecular Structure Prediction (2024) | 需要 GPU 推理整条结构预测链 |
| 06 | Learning the Language of Protein Structure (structure tokenizer) (2024) | 只有 CASP14 天然结构，无模型预测输出 |
| 07 | MSAGPT: Neural Prompting Protein Structure Prediction via MSA GPT (2024) | 终指标依赖 AF2 推理 |
| 08 | Sequence-Augmented SE(3)-Flow Matching (FoldFlow-2) (2024) | 需要生成式训练；仓库只有 1.4 KB 示例片段 |
| 09 | Design Proteins Using Large Language Models (2024) | 需要 GPU 微调 |
| 10 | scFusionTTT: Single-cell transcriptomics and proteomics fusion (2024) | 仓库仅 1 个 blob，数据不在仓库 |
| 11 | EL-PACA: Ensembled Low-dimensional Projections for Cell-type Annotation (2024) | 数据在 GEO，需申请或大规模下载 |
| 12 | SCREADER: Prompting LLMs to Interpret scRNA-seq Data (2024) | 代码链接是短链，无法解析 |
| 14 | NLSDeconv companion benchmark data (2025) | 基准数据不在仓库，需要外部下载 |
| 15 | STCGAN: cycle-consistent GAN for ST deconvolution (2025) | 需要 GAN 训练 |
| 16 | SPADE: spatial deconvolution for domain-specific cell-type estimation (2024) | R 包，需要 R 运行时与非平凡预处理 |
| 20 | Benchmarking atlas-level data integration (scIB) (2022) | 仓库无指标结果表，需跑完整 integration pipeline |
| 21 | ClusterMatch: multi-scale cluster alignment for scRNA-seq (2024) | 只有 celltype 标签，无嵌入或聚类结果 |
| 22 | STACAS: semi-supervised integration of single-cell data (2024) | R 包，同 16 |
| 24 | PerturBench: benchmarking models for cellular perturbation analysis (2024) | 数据集需大规模子集化，仓库只有评估 API |
| 25 | Cradle-VAE: counterfactual artefact disentanglement for perturbation modelling (2024) | 需要 VAE 训练 |
| 28 | MetaBinner: ensemble binning of metagenome-assembled genomes (2023) | 多工具流水线，单任务无法离线复现 |
| 34 | Deciphering spatial domains from spatially resolved transcriptomics with an adaptive graph attention auto-encoder (2022) | 仓库无数据 blob，示例数据由脚本下载 |
| 36 | Population-level integration of single-cell datasets enables multi-scale analysis across samples (2023) | 无数据 blob，需下载并训练 |
| 38 | scDesign3 generates realistic in silico data for multimodal single-cell and spatial genomics (2023) | R 包，模拟参数需在真实数据上拟合 |
| 44 | Mapping single-cell data to reference atlases by transfer learning (2021) | 参考映射需要预训练模型与大型图谱 |

## 推进顺序

1. 33 Tangram：仓库自带两份 h5ad 与 tests 冻结断言，最近的下一道复现型题。
2. 01、27、32 三篇数据已在仓库，但要做成复现型题需要先确认作者的评测脚本能脱离完整流水线单跑。
3. 其余需要一次外部下载的 18、30、31、37、40、41、42，下载后再判断能否复现。
4. 阻塞表里的 24 篇要变成可做题，前提是作者发布了完整复现脚本或小规模输入 + 参考输出。
