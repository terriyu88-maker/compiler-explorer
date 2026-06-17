define i32 @gvn_example(i32 %x, i32 %y, i32 %flag) {
entry:
  %cmp = icmp sgt i32 %flag, 0
  br i1 %cmp, label %if, label %else

if:
  %mul1 = mul nsw i32 %x, 2
  %add1 = add nsw i32 %mul1, %y
  br label %merge

else:
  %mul2 = mul nsw i32 %x, 2
  %add2 = add nsw i32 %mul2, %y
  br label %merge

merge:
  %result = phi i32 [ %add1, %if ], [ %add2, %else ]
  %mul3 = mul nsw i32 %x, 2
  %add3 = add nsw i32 %mul3, %y
  %final = add nsw i32 %result, %add3
  ret i32 %final
}
