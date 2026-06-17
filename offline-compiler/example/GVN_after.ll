; ModuleID = '/tmp/tmpyt_6xw0t.ll'
source_filename = "/tmp/tmpyt_6xw0t.ll"

define i32 @gvn_example(i32 %x, i32 %y, i32 %flag) {
entry:
  %cmp = icmp sgt i32 %flag, 0
  br i1 %cmp, label %if, label %else

if:                                               ; preds = %entry
  %mul1 = mul nsw i32 %x, 2
  %add1 = add nsw i32 %mul1, %y
  br label %merge

else:                                             ; preds = %entry
  %mul2 = mul nsw i32 %x, 2
  %add2 = add nsw i32 %mul2, %y
  br label %merge

merge:                                            ; preds = %else, %if
  %add3.pre-phi = phi i32 [ %add2, %else ], [ %add1, %if ]
  %mul3.pre-phi = phi i32 [ %mul2, %else ], [ %mul1, %if ]
  %result = phi i32 [ %add1, %if ], [ %add2, %else ]
  %final = add nsw i32 %result, %add3.pre-phi
  ret i32 %final
}
