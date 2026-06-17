; ModuleID = '/tmp/tmpyy_64set.ll'
source_filename = "/tmp/tmpyy_64set.ll"

define i32 @early_cse(i32 %x, i32 %y) {
entry:
  %mul1 = mul nsw i32 %x, %y
  %add1 = add nsw i32 %mul1, 10
  %result = add nsw i32 %add1, %add1
  %final = add nsw i32 %result, %add1
  ret i32 %final
}
