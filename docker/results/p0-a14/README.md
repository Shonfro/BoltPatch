# P0-A.14 历史验收档案

A-input 是原始补充 DWARF ELF，B-stock 是 Stock 重写，C-patch-a 是 Patch A 重写。`raw/` 保留这三组的原始诊断、命令、GDB 日志、DWARF 转储、输出 ELF 及适用回归。对其中较大的文件做了无损 gzip 压缩，超过 64 MiB 的压缩流再分卷。归档内的对照表和环境日志是历史记录中与本交付相关的行或段落，未增补任何实验结果。

单卷用 `gzip -dc FILE.gz` 解包，多卷用 `cat FILE.gz.part-* | gzip -dc` 解包。按原始相对路径重建到临时目录后，从该目录运行 `sha256sum -c /path/to/historical-raw.sha256`。该清单记录的是原文件哈希，根目录清单记录的是交付压缩文件哈希。历史 B/C 的 ELF SHA-256 及命令保留在 `raw/`。
