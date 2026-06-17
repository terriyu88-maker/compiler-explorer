; DeadArgElim Pass 优化前
; 函数包含未使用的参数

; 情况 1：参数完全未使用
define dso_local void @unused_param(i32 noundef %a, i32 noundef %b, i32 noundef %c) #0 {
entry:
  %a.addr = alloca i32, align 4
  %b.addr = alloca i32, align 4
  %c.addr = alloca i32, align 4
  store i32 %a, ptr %a.addr, align 4
  store i32 %b, ptr %b.addr, align 4
  store i32 %c, ptr %c.addr, align 4
  ; a, b, c 都没有被加载使用！
  call void @printf(ptr @.str)
  ret void
}

; 情况 2：部分参数未使用
define dso_local i32 @partial_use(i32 noundef %x, i32 noundef %y, i32 noundef %z) #0 {
entry:
  %x.addr = alloca i32, align 4
  %y.addr = alloca i32, align 4
  %z.addr = alloca i32, align 4
  store i32 %x, ptr %x.addr, align 4
  store i32 %y, ptr %y.addr, align 4
  store i32 %z, ptr %z.addr, align 4  ; 写入但未读取
  %0 = load i32, ptr %x.addr, align 4
  %1 = load i32, ptr %y.addr, align 4
  %add = add nsw i32 %0, %1
  ret i32 %add  ; %z 从未使用
}

; 情况 3：internal 函数，部分参数未使用
define internal void @internal_func(i32 noundef %used, i32 noundef %unused) #1 {
entry:
  %used.addr = alloca i32, align 4
  %unused.addr = alloca i32, align 4
  store i32 %used, ptr %used.addr, align 4
  store i32 %unused, ptr %unused.addr, align 4  ; 未使用
  %0 = load i32, ptr %used.addr, align 4
  call void @printf(ptr @.str2, i32 %0)
  ret void
}
