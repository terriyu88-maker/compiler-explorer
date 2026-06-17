define i32 @sroa_example(i32 %n) {
entry:
  %arr = alloca [4 x i32], align 4
  %0 = getelementptr [4 x i32], [4 x i32]* %arr, i32 0, i32 0
  store i32 %n, i32* %0, align 4
  %1 = getelementptr [4 x i32], [4 x i32]* %arr, i32 0, i32 1
  store i32 %n, i32* %1, align 4
  %2 = getelementptr [4 x i32], [4 x i32]* %arr, i32 0, i32 2
  store i32 %n, i32* %2, align 4
  %3 = getelementptr [4 x i32], [4 x i32]* %arr, i32 0, i32 3
  store i32 %n, i32* %3, align 4
  %a = load i32, i32* %0, align 4
  %b = load i32, i32* %1, align 4
  %c = load i32, i32* %2, align 4
  %d = load i32, i32* %3, align 4
  %sum = add nsw i32 %a, %b
  %sum2 = add nsw i32 %sum, %c
  %sum3 = add nsw i32 %sum2, %d
  ret i32 %sum3
}
