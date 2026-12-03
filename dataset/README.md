# paper-to-harbor — 从论文出发手写的 Harbor 任务

本目录只放**逐篇手工撰写**的任务：每道题对应一篇可核对原文与代码的论文，`instruction.md`、`solution/`、`tests/` 都可直接阅读，没有模板拼接、没有批量生成脚本。

## 已完成的任务（11）

### 1. `nlsdeconv-seqfish-nnls`（复现型）

- **论文**：Chen & Chen, *NLSDeconv: an efficient cell-type deconvolution method for spatial transcriptomics data*, Bioinformatics 41(1) btae747 (2025)。
- **研究问题**：在 seqFISH+ 空间切片上，作者的解卷积模型能否把每个 spot 分解成六种脑细胞类型的比例。
- **数据**：仓库 `tinachentc/NLSDeconv`（commit `3bbe0a5`）自带 seqFISH+ 示例；`environment/data/deconv_input.npz` 为 71 spots × 2000 基因的空间矩阵、1691 细胞的参考矩阵、类型标签与基因名。
- **参考解**：`solution/repo/` vendored 仓库 `deconv.py / preprocess.py / plot.py` 等文件；`solution/solve.py` 只把 npz 拼成 AnnData，调仓库 `Deconv(ad_sc, ad_st, flist=...).SLS()`（仓库 main_example 默认的闭形式最小二乘路径），不重写方法。torch / numpy / pandas / scipy / sklearn / anndata 版本写进镜像 Dockerfile。
- **验证**：基准 `tests/expected/proportions_reference.csv` 由仓库 SLS 输出冻结；RMSE ≤ 1e-6、行和 = 1 ± 1e-6、非负、主类型一致。
- **本地实测**：参考解 reward=1.0（RMSE 5.05e-9）；列顺序打乱 0；行顺序打乱 0。

### 2. `proteingym-taxon-transfer`（复现型）

- **论文**：Notin et al., *ProteinGym: Large-scale benchmarks for protein fitness prediction and design*, NeurIPS D&B (2023)。
- **研究问题**：零样本蛋白质模型在不同物种（Human / Other_Eukaryote / Prokaryote / Virus）上的 Spearman 表现如何，哪个模型总体最强。
- **数据**：仓库 `OATML-Markslab/ProteinGym`（commit `144fe22`）的 DMS-level Spearman 表 + `reference_files/DMS_substitutions.csv` 派生的 `assay_reference.csv`（UniProt_ID / Taxon / Selection Type）。
- **参考解**：`solution/repo/` vendored 仓库 `performance_DMS_benchmarks.py`、`constants.json`、`config.json`、`utils/` 与参考映射；`solve.py` 按仓库官方口径两级聚合（先按 UniProt_ID 分组均值，再按 Taxon 分组均值），输出 `taxon_summary.csv`（`model,overall,Human,Other_Eukaryote,Prokaryote,Virus`，97 行按 overall desc）与 `summary.json`。
- **验证**：基准是仓库发布的 `Summary_performance_DMS_substitutions_Spearman.csv`，容差 5e-4；参考解 max error 0.0。
- **本地实测**：参考解 reward=1.0；列序/模型名错配判 0。
- **已知结论**（供审阅）：总体冠军 `AIDO Protein-RAG (16B)`，overall 0.518，四个 taxon 第一也是它。

### 3. `proteingym-assay-size-bias`（复现型）

- **论文**：同 `proteingym-taxon-transfer`，换论文另一张汇总表：按选择类型（Activity / Binding / Expression / OrganismalFitness / Stability）衡量模型表现。
- **数据**：同一仓库 commit 的 DMS-level 表 + 同一 `assay_reference.csv`。
- **参考解**：复用同一 vendored 仓库脚本，按 UniProt_ID → Selection Type 两级聚合，输出 `selection_type_summary.csv`（五列选择类型均值）与 `summary.json`（最难/最易选择类型、Stability 最佳模型及其分数）。
- **验证**：基准为发布 Summary 的 `Function_*` 列，容差 5e-4；参考解 max diff 0.0，97 行。
- **本地实测**：参考解 reward=1.0；选择类型归错组、Stability 分数 +1e-4 判 0。
- **已知结论**（供审阅）：最难 `Binding`（0.3315），最易 `Stability`（0.4666），Stability 最佳 `ProSST (K=2048)` 0.653。

### 4. `profiling-braycurtis-errors`

- **论文**：Zheng, Huang et al., *Challenges in benchmarking metagenomic profilers*, Nature Methods 18, 618–626 (2021)，DOI `10.1038/s41592-021-01141-3`。
- **数据**：仓库 `shihuang047/re-benchmarking` 中的 `profiling_results_table_All.txt`（251 KB，470 个物种 × 150 列），仅做 tab→逗号转换。列包含 25 个样本的**分类学真值**（`truth_tax_*`）、25 个**序列真值**（`truth_seq_*`），以及 MPA2 / bracken / kraken2 三种 profiler 在同样 25 个模拟群落上的输出，覆盖 building / gut / oral / skin / vaginal 五个生境。
- **题目**：回答"哪个 profiler 最贴近模拟群落"——用仓库 `vegan::vegdist(method="bray")` 逐样本算与分类学真值的 Bray–Curtis，给出总体与分生境均值、排名；再算"序列真值 vs 分类学真值"的平均 BC（说明 profiler 报告序列丰度时先天继承的误差），并指出跨 profiler 平均误差最大的生境。
- **参考解**：`solution/repo/alpha_and_beta_diversity_calculation.R` 是仓库原脚本；`solution/solve.R` 只做读数、逐对调用该 vegan 距离、聚合写出。环境镜像装 R 4.4 + vegan。
- **验证**：`tests/verify.py` 校验 `profiler_metrics.csv` 的三行、列名、排名顺序与 6 个数值列（1e-6），以及 `summary.json` 的四个键。
- **本地实测**：R 参考解 reward=1.0（最大误差 0.0）；把排名按误差倒序重排 reward=0（报 profiler order 不符）。
- **已知结论**（供审阅）：MPA2 平均 BC 0.0676 明显优于 bracken 0.1465 与 kraken2 0.1597；gut 是最难生境；序列真值与分类学真值的平均 BC 为 0.129，正是论文强调的"丰度定义错配"。

### 5. `profilers-auprc-detection`

- **论文**：同 `profiling-braycurtis-errors`（Nature Methods 2021），换判分口径：从"丰度误差"改成"检出能力"。
- **数据**：`Manuscript/AUPRC calculation/D_M_K_m_Raw_AbdTable_1225.txt`（150 行 × 482 列，359 KB），4 个 profiler + 2 套真值 × 25 个生境，仅做 tab→逗号。
- **题目**：回答"哪个 profiler 检出真实存在的分类群最好"——以分类学真值 `>0` 为正类、profiler 丰度为分数，按仓库 notebook 的 `precision_recall_curve + auc(recall, precision)` 口径算 PR-AUC；给出每个工具总体与分生境均值、排名，以及最容易/最难生境。
- **参考解**：`solution/repo/PR_analysis-12-24-2020.ipynb` 是仓库原 notebook；`solution/solve.py` 只按环境分组并调用其中 `updated_prc` 的 PR-AUC 路径（首点 precision/recall 取最大值）。基准已按该口径重算，不再用阶跃 AP。
- **验证**：4 行、按排名排序、6 列 1e-6。
- **本地实测**：参考解 1.0（max abs diff 0.0）；压低 Bracken 分数 → 0。
- **已知结论**（供审阅）：Bracken 0.99037 > Kraken2 0.98803 > MPA2 0.98796 > mOTUs2 0.97646；gut 最难、vaginal 最易。

### 6. `spatialprompt-benchmark-ranking`（复现型）

- **论文**：SpatialPrompt: spatially aware scalable and accurate spot deconvolution in spatial transcriptomics (2024)。
- **研究问题**：在发布的 DLPFC 解卷积基准上，SpatialPrompt 相对其余七个工具的 rOAUC 排名与 50k 规模运行时优势。
- **数据**：仓库 `swainasish/SpatialPrompt`（commit `b194d38`）发布的 `Figures/figure2/Figure2DLPFC_benchamark_results.xlsx`；两个 sheet 导出为 `roauc_by_celltype.csv`、`runtime_by_scale.csv`。
- **参考解**：`solution/repo/` vendored 仓库 `benchmark/`、`py_package/`、xlsx、LICENSE、README；`solve.py` 按发布工作簿口径复现 mean rOAUC、胜场、rank 与 50k 相对加速比，不重算预测分数。
- **验证**：8 行、排名顺序、胜场数精确、`mean_roauc` 与 speed-up 1e-6，NaN 只出现在 GraphST / SONAR；基准冻结自发布工作簿。
- **本地实测**：参考解 1.0（max roauc diff 0.0）；胜场数改 11 → 0；给 GraphST 填 0 → 0。
- **已知结论**（供审阅）：SpatialPrompt 0.7201 居首（5 胜），GraphST 0.7068 次之（5 胜），最慢 RCTD，相对加速比 310.2。

### 7. `celltypist-ortholog-asymmetry`（复现型）

- **论文**：Dominguez Conde et al., *Cross-tissue immune cell analysis reveals tissue-specific features in humans*, Science (2022)，CellTypist。
- **研究问题**：作者人-鼠同源基因映射表里，有多少一对一、多少多对多同源，两侧不对称程度如何。
- **数据**：仓库 `Teichlab/celltypist`（commit `fe35756`）自带 `Ensembl105_Human2Mouse_Genes.csv`（47,164 行、两列、无表头），shipped 数据与该文件 byte-identical。
- **参考解**：`solution/repo/` vendored 仓库 `models.py / samples.py / logger.py` 与样本映射；`solve.py` 复刻 `Model.convert` 的无表头读取、dropna、drop_duplicates、1:1 过滤口径做统计。
- **验证**：JSON 九个整数逐一相等；多同源 CSV 行数/行序/计数完全一致；基准冻结自 shipped 映射表。
- **本地实测**：参考解 1.0（1147 行）；少一行 → 0；`n_pairs` 改错 → 0。
- **已知结论**（供审阅）：19,019 个人类基因里 1,147 个有 ≥2 个小鼠同源基因，一对一配对 16,757 个。

### 8. `graphst-layer-spatial-coherence`（阻塞，未合规）

- **论文**：Long et al., *Spatially informed clustering, integration, and deconvolution of spatial transcriptomics with GraphST*, Nature Communications (2023)。
- **数据**：仓库 `Data/151673/metadata.tsv` 取七列（barcode/tissue/row/col/Cluster/discard/sum_umi），4,226 个 spot。
- **题目**：在保留 spot 上按六个 Visium 偏移建六边形晶格，统计边数、层内边比例、边界 spot、孤立 spot、平均度，并给出每个 cluster 的 spot 数、层内边、边界 spot 与连贯性。
- **验证**：JSON 七个整数精确、两个浮点 1e-6；CSV 行序、整数列精确、coherence 1e-6。
- **本地实测**：参考解 1.0（coherence 0.6127）；`n_edges` 改成 12150 → 0。
- **已知结论**（供审阅）：4,181 个保留 spot、12,152 条边、74.6% 为层内边；cluster 2 最连贯（0.817），cluster 3 最碎（0.245）。

### 9. `deepst-cortical-depth-axis`（阻塞，未合规）

- **论文**：Xu et al., *DeepST: identifying spatial domains in spatial transcriptomics by deep learning*, Nucleic Acids Research (2022)。
- **数据**：仓库 `data/DLPFC/<slice>/metadata.tsv` 取六列（barcode/sample_name/row/col/layer_guess/discard），12 张切片，2.1 MB。
- **题目**：剔除 `discard == TRUE` 与 `WM`/空注释后，逐切片逐层给出 spot 数、`row` 的均值/最小/最大；判断每张切片的层号顺序是否沿 array row 严格单调；把每张切片内部归一化到 [0,1] 后求每层的总体标准差，找出层间漂移最大的层。
- **验证**：五个整数精确、层名精确、`max_depth_sd` 1e-6；CSV 行序、切片/层顺序、三个整数列精确、`mean_row` 1e-6。
- **本地实测**：参考解 1.0（64 行、42,507 个 spot、12/12 单调、Layer3 漂移最大 sd=0.2328）；`monotone_slices` 改成 11 → 0。
- **已知结论**（供审阅）：12 张切片全部单调，说明 array row 是稳定的皮层深度轴；Layer1 与 Layer6 归一化后恒为 0 与 1，Layer3 的层间位置最不稳（0.233），Layer5 最稳（0.085）。
- **阻塞原因**：现有题面只在 metadata 上做统计，solution 为自写晶格/深度轴分析，不符合复现口径。合规改造需要仓库 `filtered_feature_bc_matrix.h5` 全表达矩阵 + torch 训练出的 domain 标签（GraphST），或 12 切片全表达矩阵 + DeepST 训练 domain 标签（DeepST）；两者仓库均未随附冻结 ARI/NMI 参考表，暂按阻塞登记。

### 10. `pydeseq2-deseq2-parity`（第一道复现型任务）

- **论文**：Muzellec et al., *PyDESeq2: a python package for bulk RNA-seq differential expression analysis*, Bioinformatics (2023)。
- **复现对象**：论文用来验证"与 R DESeq2 数值一致"的那组实验——同一份 synthetic counts，单因素 `~condition` 与双因素 `~condition + group` 两个设计，外加 `lfc_shrink` 后的 LFC。
- **数据与基准**：`datasets/synthetic/test_counts.csv` 与 `test_metadata.csv` 原样随题；判定基准是仓库 `tests/data/{single_factor,multi_factor}` 里由 DESeq2 v1.34.0 跑出的 `r_test_res.csv`、`r_test_lfc_shrink_res.csv`。
- **题目**：以研究问题的形式提问——纯 Python 实现能否在数值上替代 R DESeq2；要求在镜像里装好的 `pydeseq2==0.7.0` 上跑两个设计 + 一次 shrink，产出三张表和一份摘要。
- **参考解**：`solution/repo.toml` 记录仓库、commit（v0.7.0）与安装方式，`solve.sh` 直接调作者包的入口，不重写方法。
- **验证**：表头、行序、基因名精确，六个统计量按 `rtol=1e-2, atol=1e-10` 与 R 输出比对；`n_sig_condition=3`、`n_sig_group=5`、top gene 分别为 `gene2` / `gene4`。
- **本地实测**：参考解 1.0（PyDESeq2 与 R 的 LFC 差 2e-6、p 值差 1.4e-4）；把 `~condition` 的表当成双因素结果 → 0，反转 contrast → 0，漏掉 shrink → 0。

### 11. `harmonypy-harmony2-parity`（第二道复现型任务，solution 为整仓 vendored）

- **论文**：Korsunsky et al., *Fast, sensitive and accurate integration of single-cell data with Harmony*, Nature Methods (2019)；代码取 `slowkow/harmonypy` v2.1.0（C++/Armadillo 重实现）。
- **复现对象**：论文的核心主张——同一套 soft k-means 在低维嵌入上吸收供体位移后，重实现应当落在 R 原版同一个解上。仓库为这件事冻结了一份 R（harmony2 分支）跑出的参考嵌入 `data/pbmc_3500_pcs_harmony2.tsv.gz`。
- **数据**：`pbmc_3500_pcs.tsv.gz`（3,500 细胞 × 30 PC）与 `pbmc_3500_meta.tsv.gz`（`donor`, `cell`），原样取自仓库，未裁剪。
- **题目**：交出 `/app/harmonized.csv`（`cell,PC1..PC30`，3,500 行）与 `/app/parity.json`（细胞数、PC 数、簇数、迭代次数、首末目标值）。
- **参考解**：`solution/repo/` 是整仓（去掉 `.git`、figures、notebooks 与 79 MB `data/`），`solution/repo.toml` 记 URL + commit；`solve.sh` 只调 `solution/adapter.py`，adapter 只读 TSV、调 `harmonypy.run_harmony`、写两个文件，算法全在仓库里。
- **验证**：30 个 PC 逐个与 R 参考嵌入算 Pearson，每个 ≥ 0.99、均值 ≥ 0.995；`n_clusters`、`n_harmony_iterations` 精确，首末目标值 `rtol=1e-2`。
- **本地实测**：参考解 1.0（min 0.998455、mean 0.999138，K=100、6 次迭代、目标 795.33→644.20，与仓库测试声明的 ≥0.998 一致）；两种错法判 0——直接把未校正的 PC 交上去（PC4 相关 0.825）、簇数写 50。重复运行与 `ncores=1` 的结果逐位相同。

## 每个任务的固定结构

```
<task>/
  instruction.md        题面：背景、输入、必须遵循的流程、交付物、评分方式
  task.toml             Harbor 配置（artifacts / verifier / agent / environment）
  environment/
    Dockerfile          固定依赖版本，把数据拷到 /app/data
    data/               真实输入数据（体量见下）
  solution/
    solve.sh            入口
    repo/               作者仓库（vendored，去 .git）
    repo.toml           URL + commit + 入口 + 参考基准来源
    adapter.py         只做 IO 的驱动（可选）
  tests/
    Dockerfile          验证镜像
    test.sh             入口，写 /logs/verifier/reward.txt
    verify.py           判定逻辑
    expected/           冻结的参考结果
```

## 撰写协议（每道题都走完这五步）

1. **选论文**：近五年、做真实生物数据分析、公开代码，且数据能压到可离线判定的体量。
2. **取真实数据**：只用作者发布的数据或官方表格；任何裁剪都写进 `instruction.md` 与 `task.toml:data_origin`。
3. **写题面**：只给科学问题、输入语义、必须固定的计算约定（归一化、缺失值、并列处理、列顺序），不给实现代码。
4. **写参考实现并跑通**：在本地用与容器相同的依赖版本运行，结果冻结为 `tests/expected/`。
5. **验伪**：至少构造两种"看起来对但错"的提交（顺序错、数值近似错、漏归一化），确认都得 0。

## 规模与进度（如实说明）

- 论文索引：46 篇（`../papers.csv`）；按"能否做成可离线判定的 Harbor 任务"标注了 high / medium / low。
- 已手写任务：11 个，覆盖 9 篇论文；其中 9 道已按 `../TASK_ANATOMY.md` 改造成"研究问题 + 整仓参考解 + 仓库冻结参考值"；`graphst-layer-spatial-coherence`、`deepst-cortical-depth-axis` 两道阻塞（缺全表达矩阵与冻结训练产物），逐篇台账见 `../STATUS.md`（46 行全覆盖）。
- 手写速度的现实约束：一道题包含读论文、取数、写题面、写参考实现、构造失败样例、本地跑验证，实际约 30–60 分钟。100 道题不是"再跑一次脚本"，而是数十小时的人工工作。
- 因此本目录按"每轮交付若干道"推进，而不是一次性生成。下一批候选（readiness=high）：
  1. `scIB`（Luecken 2022）：按论文公式复算 bio-conservation / batch-correction 加权总分并排序方法。**阻塞**：仓库 `theislab/scib` 内没有可直接判定的指标结果表，需自己跑完整 pipeline，超出"离线小数据"范围。
  2. `Spotless`（2023）：复算 deconvolution 的 RMSE 与 JSD。**阻塞**：`saeyslab/spotless-benchmark` 仓库不含小数据，数据托管在 Zenodo/外部。
  3. `MIME`（2023）：空间转录组解卷积评测。**阻塞**：`fjuradorueda/MIME` 主分支无 CSV 结果表。
  4. `FlashDeconv`（2025）：用 numpy 复现 sketching 近似的比例估计。**阻塞**：需要先复现其预处理，暂无随仓库发布的小样例。
