; ModuleID = '/tmp/tmpf2vkxd1j.ll'
source_filename = "/tmp/tmpf2vkxd1j.ll"

define i32 @sroa_example(i32 %n) {
entry:
  %sum = add nsw i32 %n, %n
  %sum2 = add nsw i32 %sum, %n
  %sum3 = add nsw i32 %sum2, %n
  ret i32 %sum3
}
