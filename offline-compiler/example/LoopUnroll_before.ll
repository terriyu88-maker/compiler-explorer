; LoopUnroll Pass 优化前
; 纯 SSA 形式，适合循环展开
; 特点：包含固定 4 次迭代的循环

define i32 @loop_unroll_example() {
entry:
  br label %loop

loop:
  %i = phi i32 [ 0, %entry ], [ %i.next, %body ]
  %sum = phi i32 [ 0, %entry ], [ %add, %body ]
  %cond = icmp slt i32 %i, 4
  br i1 %cond, label %body, label %exit

body:
  %add = add i32 %sum, %i
  %i.next = add i32 %i, 1
  br label %loop

exit:
  ret i32 %sum
}
