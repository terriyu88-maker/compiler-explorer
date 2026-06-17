// CorrelatedValuePropagation Pass 示例
// 作用：基于条件分支传播已知值，消除冗余比较

// 编译命令：
// clang -O0 -S -emit-llvm CorrelatedValuePropagation.c -o CorrelatedValuePropagation_before.ll
// opt -correlated-propagation CorrelatedValuePropagation_before.ll -S -o CorrelatedValuePropagation_after.ll

int propagate_values(int x, int y) {
    if (x == 5) {
        if (y > 0) {
            // 这里 x 已知为 5
            if (x == 5) {
                return x + y;  // 条件总是 true
            }
        }
    }
    return 0;
}

int compare_same_value(int a, int b) {
    if (a > b) {
        // 这里 a > b 已确定
        if (a <= b) {
            // 这个分支永远不会执行
            return -1;
        }
        return a - b;
    }
    return 0;
}
