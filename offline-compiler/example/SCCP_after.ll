; ModuleID = '/tmp/tmpxzx0wa2k.ll'
source_filename = "/tmp/tmpxzx0wa2k.ll"

define i32 @sccp_example(i32 %x) {
entry:
  br i1 true, label %true, label %false

true:                                             ; preds = %entry
  %result1 = add i32 %x, 10
  ret i32 %result1

false:                                            ; preds = %entry
  ret i32 undef
}
