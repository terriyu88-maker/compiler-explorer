// LICM Pass 示例
// 作用：Loop Invariant Code Motion - 将循环不变代码移到循环外

// 编译命令：
// clang -O0 -S -emit-llvm LICM.c -o LICM_before.ll
// opt -licm LICM_before.ll -S -o LICM_after.ll

int loop_invariant(int* arr, int n, int multiplier) {
    int sum = 0;
    int scale = multiplier * 100;  // 循环不变！
    
    for (int i = 0; i < n; i++) {
        int offset = i * 2;        // 随 i 变化，不能移动
        int scaled = scale * 2;    // 循环不变！可以移动
        sum += arr[i] * scaled;
    }
    return sum;
}
