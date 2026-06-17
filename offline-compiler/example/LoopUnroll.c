// LoopUnroll Pass 示例
// 作用：展开循环，减少分支开销，增加指令级并行

// 编译命令：
// clang -O0 -S -emit-llvm LoopUnroll.c -o LoopUnroll_before.ll
// opt -loop-unroll LoopUnroll_before.ll -S -o LoopUnroll_after.ll

int sum_array(int* arr, int n) {
    int sum = 0;
    for (int i = 0; i < n; i++) {
        sum += arr[i];
    }
    return sum;
}

// 固定次数循环（更容易展开）
int sum_four(int a, b, c, d) {
    int sum = 0;
    int arr[4] = {a, b, c, d};
    for (int i = 0; i < 4; i++) {
        sum += arr[i];
    }
    return sum;
}
