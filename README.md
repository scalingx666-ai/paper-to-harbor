# paper-to-harbor

近五年生物信息学论文 → 可核对原文、可离线判定的 Harbor 任务。全部手写，不用模板、不批量生成。

## 目录

```
papers.csv            46 篇论文索引（2019–2026，40 篇有公开代码）
dataset/README.md     任务撰写协议、已完成任务说明、进度
dataset/tasks/
  nlsdeconv-seqfish-nnls/        空间转录组 NNLS 解卷积（NLSDeconv, Bioinformatics 2025）
  proteingym-taxon-transfer/     蛋白适应度预测的跨物种泛化（ProteinGym, NeurIPS D&B 2023）
  proteingym-assay-size-bias/    DMS 通量/选择类型是否主导 zero-shot 分数（ProteinGym, 2023）
  profiling-braycurtis-errors/   三种宏基因组 profiler 的丰度误差复算（Nature Methods 2021）
  profilers-auprc-detection/     四种 profiler 的检出 AP 与生境排序（Nature Methods 2021）
  spatialprompt-benchmark-ranking/  空间解卷积精度排名 + 50k 运行时加速比（SpatialPrompt, 2024）
  celltypist-ortholog-asymmetry/  人-鼠同源映射的不对称统计（CellTypist, Science 2022）
  graphst-layer-spatial-coherence/  Visium 六边形晶格与皮层分层空间连贯性（GraphST, Nat Commun 2023）
  deepst-cortical-depth-axis/      12 张 DLPFC 切片的皮层深度轴一致性核查（DeepST, NAR 2022）
  pydeseq2-deseq2-parity/          跑 PyDESeq2 复现论文与 R DESeq2 的对比表（Bioinformatics 2023）
  harmonypy-harmony2-parity/       Harmony 的 C++ 重实现与 R 版嵌入逐位对齐（Nat Methods 2019）
```

## 论文表

`papers.csv` 的列：

| 列 | 含义 |
|---|---|
| `title` / `year` / `platform` / `identifier` | 标题、年份、平台（arXiv / bioRxiv / 期刊）、arXiv ID 或 DOI |
| `url` | 可访问的原文或摘要页 |
| `code_url` | 作者公开的代码仓库；为空表示检索结果中未见可解析链接 |
| `subfield` | 空间转录组、整合、扰动、蛋白、宏基因组、任务方法论 |
| `public_code` / `public_data` | 是否公开代码 / 数据 |
| `harbor_readiness` | 能否做成可离线判定的任务：high / medium / low |
| `note` | 判断依据，或已落地为哪道题 |

全部条目来自实际检索结果，没有凭记忆补 ID；拿不到可解析链接的格子留空而不是猜。

## 方法来源

题目结构借用了三篇 paper-to-task 工作：

- **PaperBench**（arXiv:2504.01848）：把"复现论文"拆成层级 rubric，叶子节点二值判定。这里用它约束"每道题的判定必须可分解、可复算"。
- **PaperBenchX**（arXiv:2610.39744）：跨学科的复现任务必须提供 domain-native 环境与可重放的证据，而不是只比一个数字。这里体现为：输入数据随任务发布、参考实现可运行、判定脚本只读交付物。
- **BioCoder**（arXiv:2308.16458）：生信任务的可执行性优先于文本相似度。

与 PaperBench 的差异：PaperBench 要求从零复现整篇论文且禁止看作者代码；本数据集把范围收窄到"论文里一个定义清楚的研究问题"，使用作者发布的数据，参考解直接调用作者开源仓库（vendored 或 pinned commit），adapter 只做 IO，不重写方法。

## 题面写法

`STYLE.md` 记录了从 Terminal-Bench-Science 任务题面归纳出的写法规则，以及本仓库一处改前/改后的对照。七道旧题的 `instruction.md` 已按该规则重写，新增三题直接按该规则起草。

## 判定契约

每个任务的 `tests/test.sh` 在容器内执行 `verify.py`，写出 `/logs/verifier/reward.txt`（0.0 或 1.0），并打印一行 JSON 诊断。判定只读任务交付物，不读题面、不调用网络。

## 已做的验证

| 任务 | 参考解 | 失败样例 |
|---|---|---|
| `nlsdeconv-seqfish-nnls` | reward 1.0，RMSE 5.05e-9 | 列顺序错 → 0；行顺序错 → 0（RMSE 0.202） |
| `proteingym-taxon-transfer` | reward 1.0，最大误差 0.0（对发布 leaderboard，容差 5e-4） | 模型顺序错 → 0；最优模型改错 → 0 |
| `proteingym-assay-size-bias` | reward 1.0，97 行最大误差 0.0 | 某模型 n_assays 改成 217 → 0；Stability 中位数 +1e-4 → 0；最难选择类型改错 → 0 |
| `profiling-braycurtis-errors` | reward 1.0，最大误差 0.0 | profiler 顺序/排名颠倒 → 0；最难生境改成 skin → 0 |
| `profilers-auprc-detection` | reward 1.0，最大误差 0.0 | 按 AP 升序重排 → 0（tool order 不符） |
| `spatialprompt-benchmark-ranking` | reward 1.0，最大误差 0.0 | 赢家数改成 11 → 0；给缺失 50k 的工具填 0 → 0 |
| `celltypist-ortholog-asymmetry` | reward 1.0（1147 行） | `n_incomplete_rows` 改成 21809 → 0 |
| `graphst-layer-spatial-coherence` **阻塞，未合规** | 旧 metadata 统计题 reward 1.0，待补全表达矩阵与训练产物后改造 | — |
| `deepst-cortical-depth-axis` **阻塞，未合规** | 旧 metadata 统计题 reward 1.0，待补全表达矩阵与训练产物后改造 | — |
| `pydeseq2-deseq2-parity` | reward 1.0（3/5 显著基因与 R 一致） | 把 `~condition` 的结果当成 `~condition + group` → 0 |

**容器内验证（2026-12-03 补做）**：11 道题都在 Docker 里跑通了——`environment/Dockerfile` 构建镜像、`/solution/solve.sh` 在容器内执行、`tests/` 镜像再对 `/app` 交付物判分。全部 reward 1.0。复现脚本：`tools/verify_in_docker.sh <task-dir>`（构建环境镜像 → 挂 `/solution`、`/app` 跑参考解 → 用 tests 镜像判分并读 `/logs/verifier/reward.txt`）。

本轮在容器内暴露并修好的问题：

| 任务 | 问题 | 修法 |
|---|---|---|
| `profiling-braycurtis-errors` | `solve.R` 用 `"{\\n"` 拼 JSON，写出的是字面 `\n`，`json.loads` 直接报错 | 改成 R 的 `"\n"` 真换行 |
| `profiling-braycurtis-errors` | `FROM r-base:4.4` 标签不存在 | 固定到 `r-base:4.4.1` |
| `harmonypy-harmony2-parity` | `verify.py` 把整段 JSON 写进 `reward.txt`，不是数值 | 改为写 `1.0`/`0.0`，JSON 只打到 stdout |
| `nlsdeconv-seqfish-nnls` | solve.py 硬编码 `/solution/repo` | 默认相对脚本目录，允许 `REPO_DIR` 覆盖 |

容器内 arm64 跑出的数值与冻结基准一致：nlsdeconv RMSE 1.2e-8（容差 1e-6）、ProteinGym 两题 max diff 0.0、harmonypy min PC 相关 0.9984（阈值 0.99）、pydeseq2 与 R 的 3/5 显著基因一致、R 题 BC 误差 0.0。

## 逐篇状态

`STATUS.md` 按 32 篇论文逐行记录：哪几篇已落成任务、哪几篇只差一次外部取数、哪几篇卡在"没有可离线判定的小数据"。这份表是"每篇一道题"的进度台账。

## 下一步

`dataset/README.md` 末尾记了下一批候选与它们的阻塞原因（scIB、Spotless、MIME 的仓库里没有可直接判定的小数据；FlashDeconv 需要先复现其预处理）。每新增一道都走同样的五步协议，手写题面、独立写参考解、冻结期望值、造失败样例。

## 题面结构

每道题怎么写、solution 允许的两种形态（vendored repo / pinned install）、verifier 的基准来源，见 `TASK_ANATOMY.md`。2026-12-03 起只收这类题：instruction 提研究问题，solution 用作者开源的代码，verifier 对论文或仓库发布的参考数值。
