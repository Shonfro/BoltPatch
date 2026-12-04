# 源码重建

上游源码归档已随包冻结。需要 Linux x86-64、Clang/Clang++ 18.1.3、CMake、Ninja 和 zlib 开发库。以下命令从包根目录运行，在外部构建目录生成 BOLT。

```bash
bundle=$PWD
(cd patch/upstream && sha256sum -c ../validation/upstream-source.sha256)
work=$(mktemp -d)
tar -xJf "$bundle/patch/upstream/llvm-project-23.1.5.src.tar.xz" -C "$work"
src="$work/llvm-project-23.1.5.src"
"$bundle/patch/apply.sh" "$src"
(cd "$src" && sha256sum -c "$bundle/patch/validation/patched-source.sha256")
cmake -S "$src/llvm" -B "$work/build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=clang-18 \
  -DCMAKE_CXX_COMPILER=clang++-18 -DLLVM_ENABLE_PROJECTS=bolt \
  -DLLVM_TARGETS_TO_BUILD=X86 -DLLVM_ENABLE_ASSERTIONS=OFF \
  -DLLVM_APPEND_VC_REV=OFF -DLLVM_ENABLE_ZLIB=ON -DLLVM_ENABLE_ZSTD=OFF \
  -DLLVM_ENABLE_LIBXML2=OFF -DLLVM_ENABLE_TERMINFO=OFF
cmake --build "$work/build" --target llvm-bolt
"$work/build/bin/llvm-bolt" --version
```

发行版配置关闭 VCS 版本追加，所以 `--version` 中的 BOLT revision 为 `<unknown>`。以包内 SHA-256 鉴别验收二进制。记录中的逐字节重链接复核使用已独立构建的同配置 23.1.5 基线归档成员；不同宿主和链接配置的完整构建可能产生不同的二进制指纹。

[应用日志](validation/clean-apply.log) · [改动文件哈希](validation/patched-source.sha256) · [独立重链接日志](validation/independent-build.log)
