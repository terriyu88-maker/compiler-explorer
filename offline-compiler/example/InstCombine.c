// InstCombinePass 演示示例
// 作用：指令合并优化，简化算术运算、消除冗余指令
// 优化效果：减少指令数量，x+0→x, x*1→x, x*2→x<<1
//
// 注意：为了清晰展示 Pass 效果，本示例直接使用 LLVM IR
// 查看 InstCombine_before.ll 和 InstCombine_after.ll

// C 语言等效代码（参考）

// 各种算术优化
int inst_combine(int x) {
    int a = x + 0;      // 优化为 x
    int b = x * 1;      // 优化为 x
    int c = x * 2;      // 优化为 x << 1
    int d = x & x;      // 优化为 x
    return a + b + c + d;
}
