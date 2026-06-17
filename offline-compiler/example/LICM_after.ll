; LICM Pass 优化后
; 循环不变代码已移到循环外 (preheader)

define dso_local i32 @loop_invariant(ptr noundef %arr, i32 noundef %n, i32 noundef %multiplier) #0 {
entry:
  %sum = alloca i32, align 4
  %scale = alloca i32, align 4
  %i = alloca i32, align 4
  %offset = alloca i32, align 4
  store i32 0, ptr %sum, align 4
  %0 = load i32, ptr %multiplier, align 4
  %mul = mul nsw i32 %0, 100       ; scale 计算
  store i32 %mul, ptr %scale, align 4
  %scaled = mul nsw i32 %mul, 2    ; 【LICM】scaled 提升到 entry！
  store i32 0, ptr %i, align 4
  br label %for.cond

for.cond:
  %1 = load i32, ptr %i, align 4
  %cmp = icmp slt i32 %1, %n
  br i1 %cmp, label %for.body, label %for.end

for.body:
  %2 = load i32, ptr %i, align 4
  %mul1 = mul nsw i32 %2, 2        ; offset = i * 2 (仍在循环内)
  store i32 %mul1, ptr %offset, align 4
  ; %mul2 计算已移除！替换为使用 %scaled (从 entry 加载)
  %3 = load i32, ptr %i, align 4
  %arrayidx = getelementptr inbounds i32, ptr %arr, i32 %3
  %4 = load i32, ptr %arrayidx, align 5
  %5 = load i32, ptr %scaled, align 4
  %mul3 = mul nsw i32 %4, %5
  %6 = load i32, ptr %sum, align 4
  %add = add nsw i32 %6, %mul3
  store i32 %add, ptr %sum, align 4
  %7 = load i32, ptr %i, align 4
  %inc = add nsw i32 %7, 1
  store i32 %inc, ptr %i, align 4
  br label %for.cond

for.end:
  %8 = load i32, ptr %sum, align 4
  ret i32 %8
}
