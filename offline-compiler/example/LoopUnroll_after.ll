; LoopUnroll Pass 优化后
; 循环被完全展开，消除了循环控制开销

define dso_local i32 @sum_four(i32 noundef %a, i32 noundef %b, i32 noundef %c, i32 noundef %d) #0 {
entry:
  %arr = alloca [4 x i32], align 4
  ; 初始化数组
  store i32 %a, ptr %arr, align 4
  store i32 %b, ptr %arr, align 4
  store i32 %c, ptr %arr, align 4
  store i32 %d, ptr %arr, align 4
  ; 循环展开：4 次迭代合并
  %0 = load i32, ptr %arr, align 4
  %1 = load i32, ptr %arr, align 4
  %2 = load i32, ptr %arr, align 4
  %3 = load i32, ptr %arr, align 4
  %add = add nsw i32 %0, %1
  %add1 = add nsw i32 %add, %2
  %add2 = add nsw i32 %add1, %3
  ret i32 %add2
}
