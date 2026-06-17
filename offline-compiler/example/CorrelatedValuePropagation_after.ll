; CorrelatedValuePropagation Pass 优化后
; 冗余比较已消除，死代码已删除

define dso_local i32 @propagate_values(i32 noundef %x, i32 noundef %y) #0 {
entry:
  %cmp = icmp eq i32 %x, 5
  br i1 %cmp, label %outer_true, label %end

outer_true:
  %cmp1 = icmp sgt i32 %y, 0
  br i1 %cmp1, label %inner_true, label %end

inner_true:
  ; %cmp2 已移除！已知为 true
  ; 直接跳转到 return_sum
  br label %return_sum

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
  ; %cmp1 已知为 false，直接跳转到 live
  ; dead 基本块已删除
  br label %live

live:
  %sub = sub nsw i32 %a, %b
  ret i32 %sub

end:
  ret i32 0
}
