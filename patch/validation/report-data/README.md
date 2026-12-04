# 报告原始证据索引

## 累计 Patch 与 Fragment 登记

[最终 Patch](../../bolt-fragment-dwarf.patch) · [源码路径、函数及职责](patch-source-inventory.tsv) · [应用后逐文件 SHA-256](../patched-source.sha256)。清单中的路径相对 LLVM 源码根，行号对应应用 Patch 后的 LLVM 23.1.5 源码。`getOutputAddressRanges` 同时处理 BOLT 内部 `FunctionFragment` 与输入 ELF 中登记为单独 `BinaryFunction` 的冷片段。

| 负载 | 候选 | 登记 | 拒绝 | LOCAL FUNC / NOTYPE | 唯一父函数 | simple / non-simple / 未知 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| zstd | 142 | 142 | 0 | 0 / 142 | 142 | 137 / 5 / 0 |
| SQLite | 706 | 706 | 0 | 0 / 706 | 706 | 678 / 28 / 0 |

候选来自输入 ELF 的有大小冷符号。登记以 Stock 日志中的 `marking … as a fragment of …` 为据，拒绝数为候选中未计入成功登记的数量。父函数以输入 ELF 地址去重。SQLite 成功产出 Stock ELF 的 `--lite=true` 日志可判定 117 simple、9 non-simple，其余 580 项通过输入热地址与 `--lite=false` 的 CFG 诊断关联。全函数诊断在发射阶段失败，678 / 28 统计引用该次发射前的观测值。

[统计表](fragment-summary.tsv) · [逐片段关联记录](fragment-parent-details.tsv) · zstd [原始逐片段表](stock/zstd-fragments.tsv)和[Stock 日志](stock/zstd.log.gz) · SQLite [原始逐片段表](stock/sqlite-fragments.tsv)、[Stock 日志](stock/sqlite.log.gz)和[全函数 CFG 诊断](stock/stock-all-functions-emission-failure.log.gz)。

## GDB 冷 PC 实测

| 负载 | 变量 | Input ELF PC | OFF/ON ELF PC | ON 值 | 寄存器值（Input、OFF、ON 一致） | 完整日志 |
| --- | --- | --- | --- | ---: | --- | --- |
| zstd | `srcSize` | `0x8601e` | `0x4035da` | 9282866 | `rsi=9282866` | [Input](../replay/zstd/gdb-compress-input.log) · [OFF](../replay/zstd/gdb-compress-off.log) · [ON](../replay/zstd/gdb-compress-on.log) |
| zstd | `alreadyDecoded` | `0x9935b` | `0x405b98` | 0 | `r12=0` | [Input](../replay/zstd/gdb-decompress-input.log) · [OFF](../replay/zstd/gdb-decompress-off.log) · [ON](../replay/zstd/gdb-decompress-on.log) |
| SQLite | `iRow` | `0xaaef9` | `0x409880` | 1 | `r15=1` | [Input](../replay/sqlite/gdb-blob-input.log) · [OFF](../replay/sqlite/gdb-blob-off.log) · [ON](../replay/sqlite/gdb-blob-on.log) |
| SQLite | `nToken` | `0x132523` | `0x408e00` | 9 | `rcx=9` | [Input](../replay/sqlite/gdb-fts5-input.log) · [OFF](../replay/sqlite/gdb-fts5-off.log) · [ON](../replay/sqlite/gdb-fts5-on.log) |

四条记录的 OFF 均报告 `No symbol "…" in current context.`，ON 值与各自的 Input 值一致。PC 是 ELF 虚拟地址。完整日志保留断点及脚本输出，变量值、寄存器值和 ELF PC 的汇总见 [gdb.tsv](../replay/gdb.tsv)。

## SQLite CU 冷范围

| 统计对象 | OFF | ON |
| --- | ---: | ---: |
| 和输出 `.text.cold` 相交的 CU `DW_AT_ranges` 解码条目 | 4 | 65 |
| `.text.cold` 中由归属 CU 完整覆盖的冷符号 | 3 / 64 | 64 / 64 |
| 选中的 71 个冷符号中由归属 CU 完整覆盖的符号 | 3 / 71 | 71 / 71 |
| 全部 706 个冷符号中由归属 CU 完整覆盖的符号 | 638 / 706 | 706 / 706 |

以冻结 ELF 符号地址和大小计算半开区间。条目数按 CU 逐条计数，完整覆盖按同一 CU 的所有区间并集判断。`.text.cold` 段内有 3 个 OFF 已覆盖符号和 4 条相交的范围记录，两种计数分别对应 ELF 符号和 DWARF 条目。验收矩阵 `compile_unit=2` 统计新增覆盖的 CU DIE 个数。[CU 统计](sqlite-cu-summary.tsv) · [逐符号地址与 CU](sqlite-cu-fragments.tsv) · [相交的 DW_AT_ranges 条目](sqlite-cu-range-entries.tsv)。

## 历史表达式拒绝

隔离修订前 zstd 的 229 条 `regressed` 冷 Location 贡献中，222 条是 `UNSUPPORTED_EXPRESSION`，7 条是 `UNVERIFIED_MAPPING`，0 条是 `RELOC_UNEMITTED`，其他原因 0 条。归因按原始 DIE 与输入区间匹配诊断，优先精确区间，找不到时使用包含关系。每条贡献是输入 Location 条目在冷范围与变量作用域内的交集。该统计分母为旧版 OFF 有覆盖、旧版 ON 出现缺口的贡献，最终版的现有覆盖丢失量见 [acceptance.tsv](../replay/acceptance.tsv)。[229 条原始归因](history/regression-attribution.tsv) · [按表达式归类](history/regression-attribution-counts.txt) · [原始 Location 对照](history/location-diff.tsv) · [隔离修订前 ON 完整日志](history/zstd-pre-isolation-on.log.gz) · [归因脚本](history/attribute-regressions.py)。

## 硬件与性能

原计时同时保存了 CPU 编号 54、内核 `6.8.0-78-generic`、一对预热和七对实测。补采的 `solegpu1` 环境为 Intel Xeon Gold 6326 @ 2.90 GHz、64 个逻辑 CPU、同版本内核，`MemTotal` 为 527,990,996 kB（503.53 GiB）。CPU 型号及内存取自补采快照，原计时文件仅记录绑核编号及内核，无法仅凭计时文件核对历史硬件身份。[CPU](lscpu.txt) · [内核](uname.txt) · [内存](meminfo.txt) · [原计时环境](../timing-environment.txt)。

[原始样本](../timing-samples.tsv) · [逐对耗时与变化](timing-pairs.tsv) · [七对样本的配对统计与 95% CI](timing-ci.tsv)。对每组以 `100 × (ON/OFF − 1)` 计算七个配对变化，取中位数。固定种子执行 20,000 次整对重采样，以第 2.5 和 97.5 百分位作为区间。派生表使用原始 TSV 保存的三位小数耗时，和原汇总使用的舍入前读数存在细微差异，探针短时重写最明显。置信区间反映这组实测对的波动，样本仅七对。

## 全量 DWARF Verifier

[逐负载、逐模式的错误分类与退出码](verifier-summary.tsv)。计数只取详细 `error: ` 行，排除重复的汇总标题和 `occurred N time(s)` 统计。Input、OFF、ON 为最终重放原始日志，Stock 使用相同交付 `llvm-dwarfdump` 对各自的 Stock 产物执行 `--verify`。SQLite Stock 来自成功的 `--lite=true` 筛查。探针 Stock 用官方 23.1.5 对交付输入重放，日志记录 revision。

| 负载 | Input | Stock | OFF | ON |
| --- | --- | --- | --- | --- |
| zstd | [日志](../replay/zstd/input.verify.log) | [日志](stock/zstd.verify.log) | [日志](../replay/zstd/off.verify.log) | [日志](../replay/zstd/on.verify.log) |
| SQLite | [日志](../replay/sqlite/input.verify.log) | [日志](stock/sqlite.verify.log) | [日志](../replay/sqlite/off.verify.log) | [日志](../replay/sqlite/on.verify.log) |
| MFS 探针 | [日志](../replay/probe/input.verify.log) | [日志](stock/probe.verify.log) | [日志](../replay/probe/off.verify.log) | [日志](../replay/probe/on.verify.log) |

[统计复算脚本](summarize.py)从本包证据重建派生表。运行 `python3 patch/validation/report-data/summarize.py`。
