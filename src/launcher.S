.syntax unified
.arm
.text
.global _start
_start:
 ldr r0,[sp]
 add r9,sp,#4
 add r8,r9,r0,lsl #2
 add r8,r8,#4
 cmp r0,#1
 beq run
 ldr r0,[r9,#4]
 ldr r1,=arg_run
 bl equal
 cmp r0,#1
 beq run
 ldr r0,[r9,#4]
 ldr r1,=arg_status
 bl equal
 cmp r0,#1
 beq status
 ldr r0,=msg_version
 bl say
 mov r0,#0
 b quit

run:
 mov r7,#2
 svc #0
 cmp r0,#0
 beq child
 blt plain_exec
 mov r10,r0
 @ Block standard signals only in this short parent transaction. The child
 @ retains its original mask. EXITKILL covers unexpected tracer termination.
 mov r0,#0
 ldr r1,=all_signals
 ldr r2,=saved_mask
 mov r7,#126
 svc #0
 bl wait_child
 cmp r0,#0
 blt restart_clean
 ldr r1,=wait_status
 ldr r1,[r1]
 and r2,r1,#255
 cmp r2,#127
 bne exit_status
 mov r1,r1,lsr #8
 cmp r1,#5
 bne detach_stock
 movw r0,#0x4200
 mov r2,#0
 mov r3,#0x100000
 bl trace
 cmp r0,#0
 blt detach_stock
 ldr r11,=patch_records
preflight_loop:
 ldr r2,[r11]
 cmp r2,#0
 beq commit_start
 bl peek
 cmp r1,#0
 bne detach_stock
 ldr r1,[r11,#4]
 cmp r0,r1
 bne detach_stock
 add r11,r11,#12
 b preflight_loop
commit_start:
 ldr r11,=patch_records
commit_loop:
 ldr r2,[r11]
 cmp r2,#0
 beq committed
 ldr r3,[r11,#8]
 ldr r0,[r11,#4]
 cmp r0,r3
 beq next_commit
 bl peek
 cmp r1,#0
 bne rollback
 ldr r1,[r11,#4]
 cmp r0,r1
 bne rollback
 ldr r2,[r11]
 ldr r3,[r11,#8]
 bl poke
 cmp r0,#0
 blt rollback
 ldr r2,[r11]
 bl peek
 cmp r1,#0
 bne rollback
 ldr r1,[r11,#8]
 cmp r0,r1
 bne rollback
next_commit:
 add r11,r11,#12
 b commit_loop
committed:
 ldr r11,=patch_records
verify_complete:
 ldr r2,[r11]
 cmp r2,#0
 beq verified_complete
 bl peek
 cmp r1,#0
 bne rollback
 ldr r1,[r11,#8]
 cmp r0,r1
 bne rollback
 add r11,r11,#12
 b verify_complete
verified_complete:
 ldr r0,=msg_armed
 bl say
 b detach
rollback:
 ldr r11,=patch_records
rollback_loop:
 ldr r2,[r11]
 cmp r2,#0
 beq detach_stock
 bl peek
 cmp r1,#0
 bne restart_clean
 ldr r1,[r11,#4]
 cmp r0,r1
 beq next_rollback
 ldr r1,[r11,#8]
 cmp r0,r1
 bne restart_clean
 ldr r2,[r11]
 ldr r3,[r11,#4]
 bl poke
 cmp r0,#0
 blt restart_clean
 ldr r2,[r11]
 bl peek
 cmp r1,#0
 bne restart_clean
 ldr r1,[r11,#4]
 cmp r0,r1
 bne restart_clean
next_rollback:
 add r11,r11,#12
 b rollback_loop
detach_stock:
 ldr r0,=msg_stock
 bl say
detach:
 mov r0,#17
 mov r2,#0
 mov r3,#0
 bl trace
 cmp r0,#0
 blt restart_clean
 bl unmask
wait_exit:
 bl wait_child
 cmp r0,#0
 blt wait_failed
 ldr r1,=wait_status
 ldr r1,[r1]
 and r2,r1,#255
 cmp r2,#127
 beq wait_exit
exit_status:
 tst r1,#127
 andne r0,r1,#127
 addne r0,r0,#128
 moveq r0,r1,lsr #8
 and r0,r0,#255
 b quit
wait_failed:
 mov r0,#1
 b quit
restart_clean:
 mov r0,r10
 mov r1,#9
 mov r7,#37
 svc #0
 bl wait_child
 bl unmask
 ldr r0,=msg_restart
 bl say
 b plain_exec
child:
 mov r0,#0
 mov r1,#0
 mov r2,#0
 mov r3,#0
 mov r7,#26
 svc #0
 @ A denied TRACEME leaves the ordinary player path available.
plain_exec:
 ldr r0,=player
 ldr r1,=player_argv
 mov r2,r8
 mov r7,#11
 svc #0
 mov r0,#127
quit:
 mov r7,#1
 svc #0
 b quit

trace:
 push {r7,lr}
 mov r1,r10
 mov r7,#26
 svc #0
 pop {r7,pc}
peek:
 push {lr}
 mov r0,#2
 ldr r3,=one_word
 bl trace
 mov r1,r0
 cmp r0,#0
 ldreq r0,[r3]
 pop {pc}
poke:
 push {lr}
 mov r0,#4
 bl trace
 pop {pc}
wait_child:
 push {r7,lr}
wait_again:
 mov r0,r10
 ldr r1,=wait_status
 mov r2,#0
 mov r3,#0
 mov r7,#114
 svc #0
 cmn r0,#4
 beq wait_again
 pop {r7,pc}
unmask:
 push {r7,lr}
 mov r0,#2
 ldr r1,=saved_mask
 mov r2,#0
 mov r7,#126
 svc #0
 pop {r7,pc}
say:
 push {r1,r2,r7,lr}
 mov r1,r0
 mov r2,#0
say_len:
 ldrb r0,[r1,r2]
 cmp r0,#0
 addne r2,r2,#1
 bne say_len
 mov r0,#1
 mov r7,#4
 svc #0
 pop {r1,r2,r7,pc}
equal:
 push {r2,r3,lr}
equal_loop:
 ldrb r2,[r0],#1
 ldrb r3,[r1],#1
 cmp r2,r3
 movne r0,#0
 popne {r2,r3,pc}
 cmp r2,#0
 bne equal_loop
 mov r0,#1
 pop {r2,r3,pc}
.ltorg

@ Read-only status. Scan numeric /proc entries, match the actual exe path,
@ verify all static guards and all twelve live five-entry arrays.
status:
 ldr r0,=proc_dir
 mov r1,#0
 mov r7,#5
 svc #0
 cmp r0,#0
 blt status_unknown
 mov r5,r0
 mov r4,#0
status_batch:
 mov r0,r5
 ldr r1,=dir_buffer
 mov r2,#4096
 mov r7,#217
 svc #0
 cmp r0,#0
 beq status_found
 blt status_unknown
 ldr r6,=dir_buffer
 add r11,r6,r0
status_entry:
 sub r0,r11,r6
 cmp r0,#20
 blt status_unknown
 ldrh r0,[r6,#16]
 cmp r0,#20
 blt status_unknown
 add r0,r6,r0
 cmp r0,r11
 bhi status_unknown
 add r0,r6,#19
 bl numeric_name
 cmp r0,#1
 bne status_next
 add r0,r6,#19
 ldr r1,=suffix_exe
 bl path_for
 ldr r0,=path_buffer
 ldr r1,=read_buffer
 mov r2,#256
 mov r7,#85
 svc #0
 cmp r0,#0
 ble status_next
 cmp r0,#255
 bhi status_next
 ldr r1,=read_buffer
 mov r2,#0
 strb r2,[r1,r0]
 mov r0,r1
 ldr r1,=player
 bl equal
 cmp r0,#1
 bne status_next
 add r4,r4,#1
 cmp r4,#1
 bhi status_unknown
 add r0,r6,#19
 ldr r1,=suffix_mem
 bl path_for
 ldr r0,=path_buffer
 ldr r1,=found_path
 bl copy_string
status_next:
 ldrh r0,[r6,#16]
 add r6,r6,r0
 cmp r6,r11
 blo status_entry
 b status_batch
status_found:
 mov r0,r5
 mov r7,#6
 svc #0
 cmp r4,#1
 bne status_unknown
 ldr r0,=found_path
 mov r1,#0
 mov r7,#5
 svc #0
 cmp r0,#0
 blt status_unknown
 mov r10,r0
 ldr r11,=patch_records
status_code:
 ldr r1,[r11]
 cmp r1,#0
 beq status_profiles
 mov r2,#4
 bl mem_read
 cmp r0,#0
 bne status_unknown
 ldr r0,=read_buffer
 ldr r0,[r0]
 ldr r1,[r11,#8]
 cmp r0,r1
 bne status_stock
 add r11,r11,#12
 b status_code
status_profiles:
 ldr r1,=0x1284280
 mov r2,#192
 bl mem_read
 cmp r0,#0
 bne status_unknown
 ldr r0,=read_buffer
 ldr r1,=profile_header
 mov r2,#192
 bl copy_bytes
 ldr r4,=profile_header
 mov r5,#6
profile_loop:
 ldrb r0,[r4,#16]
 cmp r0,#5
 bne status_initializing
 ldr r1,[r4,#12]
 bl check_five
 cmp r0,#0
 bne status_initializing
 ldrb r0,[r4,#24]
 cmp r0,#5
 bne status_initializing
 ldr r1,[r4,#20]
 bl check_five
 cmp r0,#0
 bne status_initializing
 add r4,r4,#32
 subs r5,r5,#1
 bne profile_loop
 ldr r1,=0x1284280
 mov r2,#192
 bl mem_read
 cmp r0,#0
 bne status_unknown
 ldr r0,=read_buffer
 ldr r1,=profile_header
 mov r2,#192
 bl equal_bytes
 cmp r0,#1
 bne status_initializing
 ldr r0,=msg_active
 b status_print
status_stock:
 ldr r0,=msg_status_stock
 b status_print
status_initializing:
 ldr r0,=msg_initializing
 b status_print
status_unknown:
 ldr r0,=msg_unknown
status_print:
 bl say
 mov r0,#0
 b quit
numeric_name:
 push {r1,r2,lr}
 mov r2,#0
numeric_loop:
 ldrb r1,[r0],#1
 cmp r1,#0
 beq numeric_done
 cmp r1,#48
 blo numeric_bad
 cmp r1,#57
 bhi numeric_bad
 add r2,r2,#1
 cmp r2,#10
 bhi numeric_bad
 b numeric_loop
numeric_done:
 cmp r2,#0
 movne r0,#1
 moveq r0,#0
 pop {r1,r2,pc}
numeric_bad:
 mov r0,#0
 pop {r1,r2,pc}
path_for:
 push {r0,r1,r2,r3,lr}
 ldr r2,=path_buffer
 ldr r3,=proc_prefix
path_prefix:
 ldrb r12,[r3],#1
 cmp r12,#0
 strbne r12,[r2],#1
 bne path_prefix
path_pid:
 ldrb r12,[r0],#1
 cmp r12,#0
 strbne r12,[r2],#1
 bne path_pid
path_suffix:
 ldrb r12,[r1],#1
 strb r12,[r2],#1
 cmp r12,#0
 bne path_suffix
 pop {r0,r1,r2,r3,pc}
copy_string:
 push {r2,lr}
copy_string_loop:
 ldrb r2,[r0],#1
 strb r2,[r1],#1
 cmp r2,#0
 bne copy_string_loop
 pop {r2,pc}
copy_bytes:
 push {r3,lr}
copy_bytes_loop:
 ldrb r3,[r0],#1
 strb r3,[r1],#1
 subs r2,r2,#1
 bne copy_bytes_loop
 pop {r3,pc}
equal_bytes:
 push {r3,r12,lr}
equal_bytes_loop:
 ldrb r3,[r0],#1
 ldrb r12,[r1],#1
 cmp r3,r12
 bne equal_bytes_bad
 subs r2,r2,#1
 bne equal_bytes_loop
 mov r0,#1
 pop {r3,r12,pc}
equal_bytes_bad:
 mov r0,#0
 pop {r3,r12,pc}
mem_read:
 push {r2,r3,r7,lr}
 mov r3,r2
 mov r0,r10
 mov r2,#0
 mov r7,#19
 svc #0
 cmp r0,r1
 bne mem_bad
 mov r0,r10
 ldr r1,=read_buffer
 mov r2,r3
 mov r7,#3
 svc #0
 cmp r0,r3
 moveq r0,#0
 movne r0,#1
 pop {r2,r3,r7,pc}
mem_bad:
 mov r0,#1
 pop {r2,r3,r7,pc}
check_five:
 push {r1,r2,r3,lr}
 cmp r1,#65536
 blo five_bad
 tst r1,#3
 bne five_bad
 mov r2,#20
 bl mem_read
 cmp r0,#0
 bne five_bad
 ldr r0,=read_buffer
 ldr r1,=final_five
 mov r2,#20
 bl equal_bytes
 eor r0,r0,#1
 pop {r1,r2,r3,pc}
five_bad:
 mov r0,#1
 pop {r1,r2,r3,pc}
.ltorg
.balign 4
player: .asciz "/usr/local/bin/bdpprog.1"
arg_run: .asciz "run"
arg_status: .asciz "status"
proc_dir: .asciz "/proc"
proc_prefix: .asciz "/proc/"
suffix_exe: .asciz "/exe"
suffix_mem: .asciz "/mem"
msg_version: .asciz "FF_REW_PLUS VERSION=2.0.0 EARLY_EXEC RAM_ONLY\n"
msg_armed: .asciz "FF_REW_PLUS VERSION=2.0.0 STATE=ARMED BEFORE_FIRST_PLAYER_INSTRUCTION=YES\n"
msg_stock: .asciz "FF_REW_PLUS VERSION=2.0.0 STATE=SKIPPED REASON=EARLY_GUARD_REJECTED\n"
msg_restart: .asciz "FF_REW_PLUS VERSION=2.0.0 STATE=STOCK REASON=CLEAN_RESTART\n"
msg_active: .asciz "FF_REW_PLUS VERSION=2.0.0 STATE=ACTIVE\nFF=16,32,64,120,192 REW=16,32,64,120,128 OSD=1,2,3,4,5\n"
msg_status_stock: .asciz "FF_REW_PLUS VERSION=2.0.0 STATE=INACTIVE NO_WRITES=YES\n"
msg_initializing: .asciz "FF_REW_PLUS VERSION=2.0.0 STATE=INITIALIZING NO_WRITES=YES\n"
msg_unknown: .asciz "FF_REW_PLUS VERSION=2.0.0 STATE=NOT_READY NO_WRITES=YES\n"
.balign 4
player_argv: .word player,0
all_signals: .word 0xffffffff
saved_mask: .word 0
wait_status: .word 0
one_word: .word 0
final_five: .word 7,8,11,15,16
patch_records:
@@PATCH_RECORDS@@
.balign 4
profile_header: .space 192
path_buffer: .space 64
found_path: .space 64
read_buffer: .space 512
dir_buffer: .space 4096
