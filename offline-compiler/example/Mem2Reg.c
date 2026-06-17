// Mem2Reg Pass 示例
// 作用：将内存分配（alloca）转换为 SSA 寄存器

// 编译命令：
// clang -O0 -S -emit-llvm Mem2Reg.c -o Mem2Reg_before.ll
// opt -mem2reg Mem2Reg_before.ll -S -o Mem2Reg_after.ll

int compute_value(int x) {
    int a = x + 1;
    int b = x + 2;
    int c = a + b;
    return c * 2;
}
