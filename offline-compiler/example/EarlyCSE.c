// EarlyCSEPass 演示示例
// 作用：早期公共子表达式消除，同一基本块内识别重复计算
// 优化效果：避免重复计算，重用已计算的值
//
// 注意：为了清晰展示 Pass 效果，本示例直接使用 LLVM IR
// 查看 EarlyCSE_before.ll 和 EarlyCSE_after.ll

// C 语言等效代码（参考）

// 同一个基本块内的重复计算
int early_cse(int x, int y) {
    int a = x * y + 10;  // 第一次计算
    int b = x * y + 10;  // 重复计算，会被优化
    int c = x * y + 10;  // 重复计算，会被优化
    return a + b + c;
}
