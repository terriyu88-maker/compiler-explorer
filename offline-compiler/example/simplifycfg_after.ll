; ModuleID = '/workspace/offline-compiler/example/simplifycfg_before.ll'
source_filename = "/workspace/offline-compiler/example/simplifycfg_before.ll"

define i32 @simplify_cfg_example(i32 %x) {
entry:
  %cmp = icmp eq i32 %x, 0
  %. = select i1 %cmp, i32 1, i32 2
  ret i32 %.
}
