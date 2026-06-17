define i32 @sccp_example(i32 %x) {
entry:
  %a = add i32 5, 5
  %cmp = icmp sgt i32 %a, 8
  br i1 %cmp, label %true, label %false

true:
  %result1 = add i32 %x, %a
  ret i32 %result1

false:
  %result2 = sub i32 %x, %a
  ret i32 %result2
}
