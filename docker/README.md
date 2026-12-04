# 离线复现

从本目录加载随包交付的 Linux amd64 镜像归档。导入无需拉取镜像或执行 `docker build`，运行时使用空的结果目录。

```bash
sha256sum -c IMAGE.sha256
docker load -i bolt-dwarf-51295903059-23.1.5.docker.tar.gz
out=$(mktemp -d)
docker run --rm --network=none -v "$out:/experiment/results" bolt-dwarf-51295903059:23.1.5
cat "$out/acceptance.tsv"
```

隔离 Docker 28.3.2 daemon 已实际导入此归档，镜像 ID 为 `sha256:1c580a10920a14ae9e5ff875acffaf0186c20186aaffc5110c96c6129d564000`。本机容器启动受 cgroup 创建权限限制。归档内的镜像层已独立提取并跑完默认命令，验收矩阵与冻结结果一致。

默认命令重写三个负载并比较所保留的机器码、BAT、DWARF 和实际应用输出。可用已生成的结果另跑 GDB 或性能。GDB 容器需要允许跟踪它启动的本地子进程。

```bash
docker run --rm --network=none --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
  -v "$out:/experiment/results" bolt-dwarf-51295903059:23.1.5 \
  python3 scripts/gdb_checks.py results
docker run --rm --network=none -v "$out:/experiment/results" bolt-dwarf-51295903059:23.1.5 \
  python3 scripts/measure.py results results/timing 7
```

兼容 Linux x86-64 宿主也可直接运行下列命令。脚本使用包内 BOLT 和 dwarfdump，GDB 读取宿主 GDB。计时默认使用当前允许的最后一个 CPU，可通过 `BOLT_BENCH_CPU` 选择。

```bash
out=$(mktemp -d)
bash scripts/run_all.sh "$out"
python3 scripts/gdb_checks.py "$out"
python3 scripts/measure.py "$out" "$out/timing" 7
```

如需重新封装，从本目录运行 `python3 scripts/package_image.py`。也可用随包 Dockerfile 执行 `docker build --network=none -t bolt-dwarf-51295903059:23.1.5 .`，构建依赖已随包提供。

[最终归档导入记录](../patch/validation/docker-image-import.log) · [归档镜像层的重放日志](../patch/validation/docker-archive-replay.log) · [最终验收矩阵](../patch/validation/matrix.tsv)
