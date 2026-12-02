# 验收样本

输入 ELF 位于 `../../docker/workload/regression/`。`route-b.elf` 验证保留的冷 Fragment 可以发射 Location，已删除的热端继续 fail-closed。`foreign.elf` 与 `foreign-first.elf` 验证外部家族拥有者被拒绝。三者均有 P0-A.14 DWARF verifier 通过记录。

运行入口为 Docker 内的 `./scripts/run_regression.sh`。历史结果见 [regression-status.tsv](../../docker/results/p0-a14/regression-status.tsv)，补丁应用和构建见 [validation](../validation/)。
