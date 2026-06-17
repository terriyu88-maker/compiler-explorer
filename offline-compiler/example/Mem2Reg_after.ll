; Mem2Reg Pass 优化后
; 编译命令：opt -mem2reg Mem2Reg_before.ll -S -o Mem2Reg_after.ll
; 优化效果：所有 alloca/load/store 转换为 SSA 寄存器

define dso_local i32 @compute_value(i32 noundef %x) #0 {
entry:
  %add = add nsw i32 %x, 1
  %add1 = add nsw i32 %x, 2
  %add2 = add nsw i32 %add, %add1
  %mul = mul nsw i32 %add2, 2
  ret i32 %mul
}
