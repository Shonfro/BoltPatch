# Patch A

在 LLVM `llvmorg-23.1.5`（`392dfff97d29b59d77e5cac6d4b6ef2585fe7117`）的干净源码根目录应用：

```bash
patch --fuzz=0 -p1 < /home/yyliu/project/pass-design/51295903059/patch/dwarf-location-recovery.patch
```

该补丁来自 P0-A.12 正式实现的 P0-A.14 移植验收版本，文件逐字节保持一致。

- `bolt/include/bolt/Core/BinaryFunction.h` 和 `bolt/lib/Core/BinaryFunction.cpp` 提供 Location 翻译用的精确区间映射。
- `bolt/lib/Core/BinaryEmitter.cpp` 提供验证所需的内部指令标签。
- `bolt/lib/Rewrite/DWARFRewriter.cpp` 解析物理 Subprogram 及身份元数据，验证唯一 Anchor、Owner、Fragment、范围和表达式。

参见[设计说明](design/README.md)、[测试说明](tests/README.md)与[历史构建和应用记录](validation/)。
