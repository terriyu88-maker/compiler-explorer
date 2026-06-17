; DeadArgElim Pass 优化后
; 未使用的参数已被删除

; 情况 1：所有参数都未使用 - 全部移除
define dso_local void @unused_param() #0 {
entry:
  ; 参数 a, b, c 已删除
  ; alloca/store 也消失了
  call void @printf(ptr @.str)
  ret void
}

; 情况 2：只有 z 未使用 - 移除 z
define dso_local i32 @partial_use(i32 noundef %x, i32 noundef %y) #0 {
entry:
  ; %z 参数已删除
  %0 = load i32, ptr %x.addr, align 4
  %1 = load i32, ptr %y.addr, align 4
  %add = add nsw i32 %0, %1
  ret i32 %add
}

; 情况 3：internal 函数的未使用参数被移除
define internal void @internal_func(i32 noundef %used) #1 {
entry:
  %used.addr = alloca i32, align 4
  ; %unused 参数已删除
  store i32 %used, ptr %used.addr, align 4
  %0 = load i32, ptr %used.addr, align 4
  call void @printf(ptr @.str2, i32 %0)
  ret void
}
