# 32 篇论文 → 32 道题的逐篇状态

目标：`papers.csv` 里每一篇都对应一道 Harbor 任务。下表是每篇的当前状态；"阻塞"列写的是这一篇
**缺什么具体材料**才不能落成可离线判定的题，不是"不想做"。

判定准则（沿用 `dataset/README.md` 的五步协议）：题面用到的输入必须是作者公开发布的真实文件，体量能压到
几 MB 以内，参考解可离线跑通，判定只读交付物。

## 已交付（6 道题 / 5 篇论文）

| id | 论文 | 任务 | 数据来源 |
|---|---|---|---|
| 13 | NLSDeconv (Bioinformatics 2025) | `nlsdeconv-seqfish-nnls` | 仓库自带 seqFISH+ 示例 |
| 17 | SpatialPrompt (2024) | `spatialprompt-benchmark-ranking` | 仓库 `Figure2DLPFC_benchamark_results.xlsx` |
| 23 | ProteinGym (NeurIPS D&B 2023) | `proteingym-taxon-transfer`、`proteingym-assay-size-bias` | 仓库 Spearman DMS-level 表 |
| 29 | Challenges in benchmarking metagenomic profilers (Nat Methods 2021) | `profiling-braycurtis-errors`、`profilers-auprc-detection` | `profiling_results_table_All.txt`、`D_M_K_m_Raw_AbdTable_1225.txt` |
| 43 | CellTypist (Science 2022) | `celltypist-ortholog-asymmetry` | 仓库自带 Ensembl105 人-鼠同源表 |

## 可做，但需要再取一次外部数据（7 篇）

| id | 论文 | 计划任务 | 需要什么 |
|---|---|---|---|
| 01 | PaperBench (2025) | 按 rubric 树聚合叶节点判定，复算任务总分 | `data/papers/*/rubric.json` + `grading/expected_result.json`（仓库内，可直接取） |
| 27 | Causal differential networks (2024) | 用 `data/test_240.csv` 复算图级指标 | 需确认该 CSV 是否含边列表；缺邻接矩阵 |
| 32 | META tool (2022) | 从 `example_output/*.parsed_kraken_dir` 复算 AUPR | 仓库内已有 84 KB 输出，需确认 truth 列 |
| 18 | Spotless (2023) | 复算 RMSE/JSD | 数据托管在 Zenodo，需下载后裁剪 |
| 30 | MIME (2023) | 复算 sensitivity/PPV | 仓库无 CSV，需从其 figshare/Zenodo 取结果表 |
| 31 | Phage detection benchmark (2023) | 复算 AUPRC 排名 | 答案表随论文补充材料发布，需从期刊站点取 |
| 19 | FlashDeconv (2025) | 用 numpy 复现 sketching 近似 | 仓库无小样例，需按其教程生成一个小规模输入 |
| 35 | GraphST (2023) | 按空间坐标复算邻接图统计 | 仓库只有 `tissue_positions_list.csv`，表达矩阵在外部 |
| 39 | DeepST (2022) | 同上，DLPFC 坐标 | 同上 |
| 40 | Cell2location (2022) | 复算解卷积评测 | 参考与 Visium 数据托管在仓库外 |
| 41 | GEARS (2023) | 复算扰动预测评测表 | 需下载 Norman 数据集并训练 |
| 42 | CellBender (2023) | 固定输入/输出的环境 RNA 去除对比 | 需取 10x 小测试集 |

## 阻塞：缺可离线判定的小数据（20 篇，其中 5 篇见上表"只差一次取数"）

| id | 论文 | 阻塞原因 |
|---|---|---|
| 02 | PaperBenchX (2026) | 只有任务列表，无公开 rubric/判定产物 |
| 03 | BioCoder (2023) | 代码仓库链接不可解析；任务是函数级代码生成，不是分析复现 |
| 04 | ProteinBench (2024) | 只有 taxonomy，没有随仓库发布的结果表 |
| 05 | HelixFold3 (2024) | 需要 GPU 推理整条结构预测链，CPU 任务不可行 |
| 06 | Protein structure tokenizer (2024) | 只有 CASP14 天然结构，无该模型的预测输出可判 |
| 07 | MSAGPT (2024) | 终指标依赖 AF2 推理 |
| 08 | FoldFlow-2 (2024) | 需要生成式训练；仓库只有 `results_example` 的 1.4 KB 片段 |
| 09 | Protein design with LLMs (2024) | 需要 GPU 微调 |
| 10 | scFusionTTT (2024) | 仓库仅 1 个 blob，数据不在仓库 |
| 11 | EL-PACA (2024) | 数据在 GEO，需申请/大规模下载 |
| 12 | SCREADER (2024) | 代码链接是短链，无法解析 |
| 14 | NLSDeconv companion benchmark (2025) | 基准数据不在仓库，需要外部下载 |
| 15 | STCGAN (2025) | 需要 GAN 训练 |
| 16 | SPADE (2024) | R 包，需要 R 运行时与非平凡预处理 |
| 20 | scIB (2022) | 仓库无指标结果表，需跑完整 integration pipeline |
| 21 | ClusterMatch (2024) | 仓库只有 celltype 标签，无嵌入/聚类结果 |
| 22 | STACAS (2024) | R 包，同 16 |
| 24 | PerturBench (2024) | 数据集需大规模子集化，仓库只有评估 API |
| 25 | CRADLE-VAE (2024) | 需要 VAE 训练 |
| 26 | scOTGM (2024) | 仓库仅 requirements，数据在 Zenodo |
| 28 | MetaBinner (2023) | 多工具流水线，单个任务无法离线复现 |

## 推进顺序

1. 先做"可做"表里数据已在仓库的三篇（01、27、32），不需要新下载。
2. 再处理需要一次外部下载的四篇（18、19、30、31），每篇单独取数、裁剪、冻结。
3. 阻塞表里的 20 篇要变成可做题，前提是两类材料之一：作者发布的**结果表**（可直接复算）或**小规模输入 + 参考输出**（可复现）。没有这两类材料时，任何"题"都会退化成编造，这违反本项目的第一条约束。
