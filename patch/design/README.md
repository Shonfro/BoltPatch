# Fragment-aware Location recovery

Concrete Subprogram identity is defined by actual ancestry, original CU and complete input ranges. An iterative traversal validates specification and abstract-origin edges independently. Relative references stay within their CU and all refs must resolve to a Subprogram in the same DWARF context. Names must agree, and the physical BOLT anchor must be unique. Each list entry resolves a separate physical owner, validates fragment membership, and verifies linked BB boundaries and interior instruction labels before emission.

The port uses precise emitted addresses for range endpoints. Multiple runs must be non-overlapping and each run is checked in input order. The multi-range extension is limited to a single DW_OP_regN. Single-range emission also accepts a register entry value followed by stack_value or a sequence of simple register pieces. Other expressions fail closed because embedded DIE and address operands may require relocation.

Verification used --update-debug-sections with BAT enabled. The surviving cold fragments in route B are translated. The deleted hot-tail entry fails closed.
