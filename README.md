# LLVM BOLT 23.1.5 · Fragment-aware DWARF Location Recovery

本地交付包含正式 Patch A、Stock 与 Patch A 的离线 Docker 复现环境，以及 P0-A.14 已验收的原始记录和对照表。Patch A 验证 Concrete Subprogram 的物理身份、Anchor 唯一性和 Fragment 归属，并按指令边界翻译跨 Fragment 的 DWARF Location。

- [版本与冻结输入](VERSION.md)
- [补丁应用和设计](patch/README.md)
- [离线 Docker 快速使用](docker/README.md)
- [文件清单和目录大小](patch/validation/packaging/)

## 1. 校验交付文件

在交付根目录运行：

```bash
sha256sum -c manifest.sha256
```

## 2. 用 Docker 复现 Stock 和 Patch A

需要 Linux amd64 Docker 主机和可用于 GDB 的 ptrace 权限。镜像构建和实验运行均可离线完成。在交付根目录运行：

```bash
cd docker
docker build --network=none -t bolt-dwarf-recovery:23.1.5-patch-a .
mkdir -p results/current
docker run --rm --network none --cap-add SYS_PTRACE --security-opt seccomp=unconfined \
  -v "$PWD/results/current:/experiment/results" \
  bolt-dwarf-recovery:23.1.5-patch-a ./scripts/run_all.sh
```

脚本依次检查工具版本和输入哈希、解包 Clang ELF、运行 Stock 与 Patch A 重写、对照 DWARF、执行 GDB 验证及小样本回归。两组重写使用同一份补充两个 DWARF CU 的 Clang ELF 与同一份 YAML Profile。分步命令见 [Docker 使用指南](docker/README.md)。

## 3. 查看结果

新结果写入 `docker/results/current/`，其中：

| 文件 | 内容 |
|---|---|
| `run-all.status` | 全流程状态，成功时为 `PASS` |
| `target-location-entries.tsv` | 逐条 Location 的地址区间与表达式字节 |
| `gdb-summary.tsv` | 各断点的变量求值和分类 |
| `regression/status.tsv` | 路线 B、foreign、foreign-first 回归结果 |

也可直接查阅 [P0-A.14 历史验收归档](docker/results/p0-a14/)。

## 4. 将补丁应用到 LLVM 源码

如果需要自行构建 Patch A，准备干净的 LLVM `llvmorg-23.1.5` 源码（提交 `392dfff97d29b59d77e5cac6d4b6ef2585fe7117`）。把下面的源码目录替换为实际路径，从交付根目录运行：

```bash
patch_file="$PWD/patch/dwarf-location-recovery.patch"
cd /path/to/llvm-project-23.1.5.src
patch --dry-run --fuzz=0 -p1 < "$patch_file"
patch --fuzz=0 -p1 < "$patch_file"
```

应用成功后，按 [VERSION.md](VERSION.md) 配置并构建 BOLT。
