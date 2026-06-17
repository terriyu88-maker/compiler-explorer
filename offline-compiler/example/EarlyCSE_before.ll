define i32 @early_cse(i32 %x, i32 %y) {
entry:
  %mul1 = mul nsw i32 %x, %y
  %add1 = add nsw i32 %mul1, 10
  %mul2 = mul nsw i32 %x, %y
  %add2 = add nsw i32 %mul2, 10
  %mul3 = mul nsw i32 %x, %y
  %add3 = add nsw i32 %mul3, 10
  %result = add nsw i32 %add1, %add2
  %final = add nsw i32 %result, %add3
  ret i32 %final
}
