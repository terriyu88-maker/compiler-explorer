// DeadArgElim Pass 示例
// 作用：Dead Argument Elimination - 删除函数中未使用的参数

// 编译命令：
// clang -O0 -S -emit-llvm DeadArgElim.c -o DeadArgElim_before.ll
// opt -deadargelim DeadArgElim_before.ll -S -o DeadArgElim_after.ll

// 情况 1：参数完全未使用
void unused_param(int a, int b, int c) {
    printf("Hello\n");
    // a, b, c 都没有使用
}

// 情况 2：部分参数未使用
int partial_use(int x, int y, int z) {
    return x + y;
    // z 未使用
}

// 情况 3：内部函数（可安全删除参数）
static void internal_func(int used, int unused) {
    printf("Used: %d\n", used);
}

// 情况 4：外部可见函数（参数可能被子程序使用）
void external_func(int a, int b) {
    // 可能被外部调用
    return;
}
