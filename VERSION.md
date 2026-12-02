# 冻结版本

| 项目 | 版本 |
|---|---|
| LLVM 官方标签 | `llvmorg-23.1.5` |
| LLVM 完整提交 | `392dfff97d29b59d77e5cac6d4b6ef2585fe7117` |
| LLVM 源码 | 官方发行归档 `llvm-project-23.1.5.src.tar.xz`（构建时使用，交付不内置） |
| 源码 SHA-256 | `fb50b1eac93ddeb3aa8dab4cfe324dff74f4a9c2bdee6160c9e36188f8d06a6e` |
| 构建工具链 | Ubuntu Clang/Clang++ 18.1.3、CMake 3.28.3、Ninja 1.11.1 |
| 平台与配置 | Linux x86-64、Release、X86 target、BOLT project |
| GDB | Ubuntu 15.0.50.20240403-git |
| Python | 3.12.3 |

Stock 与 Patch A 都来自同一版本的官方源码，并沿用同一 Release 配置。两份二进制的 `--version` 均显示 `LLVM version 23.1.5`。官方归档没有 Git 元数据，构建禁用了 `LLVM_APPEND_VC_REV`，因此输出的 `BOLT revision` 为 `<unknown>`。标签、提交和配置记录见 `patch/validation/`。动态依赖见 [P0-A.14 环境记录摘录](docker/results/p0-a14/environment-excerpt.log)。

| 冻结资产 | SHA-256 |
|---|---|
| Stock BOLT | `5ef5354ed3173ecf592153af28c0d5912d55674c9bb55f54ba25b47543afd4a9` |
| Patch A BOLT | `4f99b174caf01fa5381a9262849ffaf6032393615a68a2ad91cb4f383e74754c` |
| 原始 Clang Release ELF | `f46381beb600a773ff572605b666c56a52ea186a245a00128d9b5b03b5f844a0` |
| Clang 补充两个 CU 的 DWARF ELF | `81cb2ffff0fe510921ef51338fbd4a295fc1c585652bfe0d60676a431f5d58af` |
| Clang LBR YAML | `87698c0c66584086a47296998504d4388262a7f516621692237d5af8c8cf60af` |

源码构建沿用以下参数。需要源码时，获取 [LLVM 23.1.5 官方发行归档](https://github.com/llvm/llvm-project/releases/tag/llvmorg-23.1.5)，核对上表归档哈希。在应用补丁前构建 Stock，应用后用同一配置构建 Patch A。

```bash
cmake -S llvm -B build-release -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/clang \
  -DCMAKE_CXX_COMPILER=/usr/bin/clang++ -DLLVM_ENABLE_PROJECTS=bolt \
  -DLLVM_TARGETS_TO_BUILD=X86 -DLLVM_ENABLE_ASSERTIONS=OFF \
  -DLLVM_INCLUDE_TESTS=OFF -DLLVM_INCLUDE_BENCHMARKS=OFF \
  -DLLVM_INCLUDE_EXAMPLES=OFF -DLLVM_ENABLE_ZSTD=OFF \
  -DLLVM_ENABLE_ZLIB=ON -DLLVM_ENABLE_TERMINFO=OFF \
  -DLLVM_ENABLE_LIBXML2=OFF -DLLVM_APPEND_VC_REV=OFF \
  -DLLVM_REVISION=392dfff97d29b59d77e5cac6d4b6ef2585fe7117 \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build-release --target llvm-bolt llvm-dwarfdump llvm-objdump llvm-readelf
```

历史构建和干净源码应用记录见 [patch/validation](patch/validation/)。
