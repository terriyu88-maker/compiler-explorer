; Mem2Reg Pass 优化前
; 编译命令：clang -O0 -S -emit-llvm Mem2Reg.c -o Mem2Reg_before.ll
; 特点：包含大量 alloca/load/store 指令

define dso_local i32 @compute_value(i32 noundef %x) #0 {
entry:
  %x.addr = alloca i32, align 4
  %a = alloca i32, align 4
  %b = alloca i32, align 4
  %c = alloca i32, align 4
  store i32 %x, ptr %x.addr, align 4
  %0 = load i32, ptr %x.addr, align 4
  %add = add nsw i32 %0, 1
  store i32 %add, ptr %a, align 4
  %1 = load i32, ptr %x.addr, align 4
  %add1 = add nsw i32 %1, 2
  store i32 %add1, ptr %b, align 4
  %2 = load i32, ptr %a, align 4
  %3 = load i32, ptr %b, align 4
  %add2 = add nsw i32 %2, %3
  store i32 %add2, ptr %c, align 4
  %4 = load i32, ptr %c, align 4
  %mul = mul nsw i32 %4, 2
  ret i32 %mul
}
