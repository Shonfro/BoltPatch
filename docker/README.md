# 离线 Docker 复现

在 Linux amd64 Docker 主机，从此目录构建。上下文内含两份原样保留的 LLVM BOLT 23.1.5 可执行文件、LLVM/DWARF 工具、GDB 15、Python、运行库和固定输入，构建无需联网。

```bash
docker build --network=none -t bolt-dwarf-recovery:23.1.5-patch-a .
mkdir -p results/current
docker run --rm -it --network none --cap-add SYS_PTRACE --security-opt seccomp=unconfined \
  -v "$PWD/results/current:/experiment/results" bolt-dwarf-recovery:23.1.5-patch-a
```

容器内运行：

```bash
./scripts/verify_environment.sh
./scripts/verify_inputs.sh
./scripts/run_all.sh
```

`verify_inputs.sh` 检查包内清单，首次使用时无损解包两个 Clang ELF 并核对原始哈希，也核对 YAML 与原始 ELF 的 build ID。原始 Clang 用于 Profile 身份与代码对照。正式重写和变量调试使用补充两个 CU 的 ELF。容器内为两份 ELF 的解包预留至少 0.5 GiB，另为实验输出预留空间。

单独运行 Stock 和 Patch A 分别使用 `./scripts/run_stock.sh`、`./scripts/run_patch_a.sh`。两个入口均采用历史 ext-TSP、CDSort、CDSplit、split-EH、ICP calls、BAT、DWARF 更新配置。重写后运行 `./scripts/compare_dwarf.sh`、`./scripts/run_gdb_tests.sh`，小样本验收可独立运行 `./scripts/run_regression.sh`。Compose 可用 `docker compose up --build --abort-on-container-exit`。

新运行的输出通过挂载保存于宿主 `results/current/`。容器内可用 `sha256sum -c results/manifest.sha256` 校验新结果。无挂载启动时可用 `docker cp CONTAINER:/experiment/results ./results-copy` 导出仍存在的容器结果。P0-A.14 的历史结果独立保存在 [results/p0-a14](results/p0-a14/)。如果 GDB 不能启动被调试进程，检查 ptrace、seccomp 和宿主配置。若 rootless BuildKit 遇到版本接口错误，原 Dockerfile 构建路径可用 `DOCKER_API_VERSION=1.51 DOCKER_BUILDKIT=0 docker build --network=none -t bolt-dwarf-recovery:23.1.5-patch-a .`。
