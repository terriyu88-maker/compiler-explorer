; CorrelatedValuePropagation Pass 优化前
; 包含可以基于条件传播优化的冗余比较

define dso_local i32 @propagate_values(i32 noundef %x, i32 noundef %y) #0 {
entry:
  %cmp = icmp eq i32 %x, 5
  br i1 %cmp, label %outer_true, label %end

outer_true:
  %cmp1 = icmp sgt i32 %y, 0
  br i1 %cmp1, label %inner_true, label %end

inner_true:
  ; 这里 %x 已知为 5（从 outer_true 分支）
  %cmp2 = icmp eq i32 %x, 5      ; ← 冗余比较！已知为 true
  br i1 %cmp2, label @@return_sum, label %end

return_sum:
  %add = add nsw i32 %x, %y
  ret i32 %add

end:
  ret i32 0
}

define dso_local i32 @compare_same_value(i32 noundef %a, i32 noundef %b) #0 {
entry:
  %cmp = icmp sgt i32 %a, %b
  br i1 %cmp, label %then, label %end

then:
  ; 这里已知 %a > %b
  %cmp1 = icmp sle i32 %a, %b    ; ← 已知为 false
  br i1 %cmp1, label %dead, label %live

dead:
  ; 死代码！永远不会执行
  ret i32 -1

live:
  %sub = sub nsw i32 %a, %b
  ret i32 %sub

end:
  ret i32 0
}
