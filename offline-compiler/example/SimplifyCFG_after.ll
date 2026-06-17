; ModuleID = '/tmp/tmp1u9h1s3z.ll'
source_filename = "/tmp/tmp1u9h1s3z.ll"

define i32 @simplify_branch(i32 %x, i32 %y) {
entry:
  %cmp = icmp sgt i32 %x, %y
  %sub1 = sub nsw i32 %x, %y
  %sub2 = sub nsw i32 %y, %x
  %result = select i1 %cmp, i32 %sub1, i32 %sub2
  ret i32 %result
}
