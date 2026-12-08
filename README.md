# 51295903059 刘昱垚


[设计文档](设计文档.pdf)

zstd 1.5.7、SQLite 3.50.4 和 Clang 18.1.3 MFS 探针均用本包中**同一个 BOLT 二进制**重新执行了 OFF/ON。累计 Patch 已在官方 LLVM 23.1.5 源码归档上用零模糊匹配应用并核验七个改动文件。以独立的 23.1.5 基线构建重新编译最终改动的两个翻译单元并重链接，所得 BOLT 与包内二进制逐字节一致。

| 冻结对象 | 标识 |
| --- | --- |
| LLVM 上游 | `23.1.5`，revision `392dfff97d29b59d77e5cac6d4b6ef2585fe7117` |
| 累计 Patch SHA-256 | `92ec370c339948040c42dd90ee9474a435858aa21398ced4e6013f8a7eff61dd` |
| 三份负载共用的 BOLT SHA-256 | `7fc1953e2a3c114daa26af588f92ed24ab14fad531c1c559f1d451ac3676e4f4` |

[累计 Patch](patch/bolt-fragment-dwarf.patch) · [源码和补丁应用说明](patch/README.md) · [逐文件源码哈希](patch/validation/patched-source.sha256) · [三个负载的二进制身份](patch/validation/binary-identity.tsv) · [独立重链接日志](patch/validation/independent-build.log) · [包内容校验清单](MANIFEST.sha256)

## 最终验收矩阵

| 负载 | OFF/ON 机器码及 BAT | Subprogram / CU 新增覆盖 | 冷位置缺失 OFF → ON | OFF 已有位置丢失 | 冷 PC 的 GDB 实测 |
| --- | --- | --- | --- | --- | --- |
| zstd | 字节一致 | 40 / 17 | 1,388 → 558（12,600 个可映射贡献） | 0 | ON 的 `srcSize=9282866`、`alreadyDecoded=0` 与原始 ELF 及寄存器一致。OFF 无法解析两变量。 |
| SQLite | 字节一致 | 68 / 2 | 2,722 → 948（64,822 个可映射贡献） | 0 | ON 的 `iRow=1`、`nToken=9` 与原始 ELF 及寄存器一致。OFF 无法解析两变量。 |
| MFS 探针 | 字节一致 | 2 / 1 | 2 → 0（`foo.cold` 的 3 个贡献） | 0 | 调用前 `0x400147` 的 `value=0` 与原始 ELF 和 RDI 一致。调用后 `0x40014c` 的入口值记录已写出，原始 ELF 与 ON 在对应点均为 `<optimized out>`。 |

“贡献”是输入 Location List 条目和冷区、变量作用域的交集。zstd 的 16 条无法确认平移的贡献在两侧都排除。OFF 位置保留检查仍遍历整份 ELF，包括未选函数。三份输入和两侧输出的全量 DWARF verifier 均返回 1，验收限于可解码记录和实际运行点位。

zstd 与 SQLite 的代码筛选分别固定 42 和 71 个函数家族，均已登记、有实际 LBR Profile、且经 Stock 证实冷位置缺失。隔离修订以 OFF 列表为基线，只对所选并已发射的物理家族添加验证通过的缺失区间。SQLite 的 Stock 筛查用 `--lite=true`，全函数发射曾因未定义临时符号失败。探针复用既有带 DWARF 的 MFS ELF，两个重写模式均不供给 BOLT 采样 Profile。交付重跑同时通过 zstd 压缩解压、SQLite SQL 输出与完整性检查，以及探针热冷路径的运行检查。

[可机读验收矩阵](patch/validation/matrix.tsv) · [全 ELF 重放验收](patch/validation/replay/acceptance.tsv) · [全部 GDB 点位](patch/validation/replay/gdb.tsv) · [zstd 筛选](patch/validation/selection/zstd.tsv) · [SQLite 筛选](patch/validation/selection/sqlite.tsv)

## 性能开销

宿主 x86-64 上绑到 CPU 54，预热一对，测七对交替顺序的 OFF/ON。下面的两侧耗时为各自的 wall-time 中位数，百分比为配对比值的中位数。重写测量关闭详细诊断。应用测量分别为 zstd 压缩加校验、SQLite 的 160,000 条订单 SQL 工作负载，以及探针 20 轮冷热路径启动。

| 负载 | BOLT 重写 OFF / ON | 配对中位变化 | 应用 OFF / ON | 配对中位变化 |
| --- | ---: | ---: | ---: | ---: |
| zstd | 293.070 / 319.138 ms | +9.103% | 71.437 / 71.613 ms | +0.270% |
| SQLite | 829.673 / 877.852 ms | +5.615% | 782.495 / 782.296 ms | +0.022% |
| MFS 探针 | 6.023 / 6.067 ms | +1.743% | 16.617 / 16.682 ms | +0.222% |

三组应用的配对变化均跨过零点。此计时记录当前运行中的波动，未设定可跨主机推广的性能门槛。

[性能明细和 CPU 时间](patch/validation/timing-summary.tsv) · [全部配对样本](patch/validation/timing-samples.tsv) · [计时环境](patch/validation/timing-environment.txt)

## 交付目录

- `patch/` 包含累计 Patch、上游源码归档、应用脚本和验收证据。
- `docker/` 包含可直接用 `docker load` 导入的 Linux amd64 镜像归档，以及 Dockerfile 和复现材料。镜像内含固定 BOLT、三个输入 ELF、Profile、筛选文件和测试脚本。

交付镜像标签为 `bolt-dwarf-51295903059:23.1.5`，镜像 ID 为 `sha256:1c580a10920a14ae9e5ff875acffaf0186c20186aaffc5110c96c6129d564000`。已通过隔离 Docker 28.3.2 daemon 实际导入并核对镜像 ID。本机 `docker run` 在创建 cgroup 时被权限限制拦截。从最终镜像归档提取镜像层后，按镜像配置在隔离根文件系统重跑三个负载，结果与冻结验收矩阵一致。GDB 和性能验收在宿主执行。

[可导入镜像归档](docker/bolt-dwarf-51295903059-23.1.5.docker.tar.gz) · [镜像 SHA-256](docker/IMAGE.sha256) · [导入与运行记录](patch/validation/docker-image-import.log) · [归档镜像层重放日志](patch/validation/docker-archive-replay.log) · [Docker 与本机复现](docker/README.md)

## 论文报告原始数据

[证据索引](patch/validation/report-data/README.md)收录累计 Patch 的源码修改清单、两套负载的 Fragment 登记与父函数分类、四个 GDB 冷 PC 的完整日志入口、SQLite CU 冷范围、历史表达式拒绝、性能原始样本与置信区间，以及 Input、Stock、OFF、ON 的全量 verifier 分类。

## AI使用情况

使用Chatgpt讨论实验方案，辅助修订设计报告，辅助实验环境搭建
