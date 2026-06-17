define i32 @simplify_branch(i32 %x, i32 %y) {
entry:
  %cmp = icmp sgt i32 %x, %y
  br i1 %cmp, label %if, label %else

if:
  %sub1 = sub nsw i32 %x, %y
  br label %exit

else:
  %sub2 = sub nsw i32 %y, %x
  br label %exit

exit:
  %result = phi i32 [ %sub1, %if ], [ %sub2, %else ]
  ret i32 %result
}
