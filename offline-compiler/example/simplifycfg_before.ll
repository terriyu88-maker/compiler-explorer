; SimplifyCFG Pass 示例 - 包含不可达基本块
; 这个 IR 展示了一个有 unreachable 基本块的函数

define i32 @simplify_cfg_example(i32 %x) {
entry:
  %cmp = icmp eq i32 %x, 0
  br i1 %cmp, label %then, label %else

then:
  br label %exit

else:
  br label %exit

exit:
  %result = phi i32 [ 1, %then ], [ 2, %else ]
  ret i32 %result

unreachable_block:
  ; 这个基本块没有任何前驱，是不可达的
  %dead = add i32 100, 200
  ret i32 %dead
}
