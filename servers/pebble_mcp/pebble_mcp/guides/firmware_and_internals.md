# Firmware, Wire Protocol & Kernel Internals

_Sections: 29_

---

# Debugging with GDB

Source: https://developer.repebble.com/guides/debugging/debugging-with-gdb/

As of SDK 3.10 (and [Pebble Tool](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md) 4.2), developers can use the powerful [GDB](https://www.gnu.org/software/gdb/) debugging tool to find and fix errors in Pebble apps while they are running in an emulator. GDB allows the user to observe the state of the app at any point in time, including the value of global and local variables, as well as current function parameters and a backtrace. Strategically placing breakpoints and observing these values can quickly reveal the source of a bug.

**Notice**  

GDB cannot be used to debug an app running on a real watch.

## Starting GDB

To begin using GDB, start an emulator and install an app:

```
$ pebble install --emulator basalt
```

Once the app is installed, begin using GDB:

```
$ pebble gdb --emulator basalt
```

Once the `(gdb)` prompt appears, the app is paused by GDB for observation. To resume execution, use the `continue` (or `c`) command. Similarly, the app can be paused for debugging by pressing `control + c`.

```
(gdb) c
Continuing.
```

A short list of useful commands (many more are available) can be also be obtained from the `pebble` tool. Read the [_Emulator Interaction_](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md#gdb) section of the [_Command Line Tool_](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md) guide for more details on this list.

```
$ pebble gdb --help
```

## Observing App State

To see the value of variables and parameters at any point, set a breakpoint by using the `break` (or `b`) command and specifying either a function name, or file name with a line number. For example, the snippet below shows a typical [`TickHandler`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#TickHandler "TickHandler") implementation with line numbers in comments:

```
/\* 58 \*/static void tick\_handler(struct tm \*tick\_time, TimeUnits changed) {/\* 59 \*/int hours = tick\_time-\>tm\_hour;/\* 60 \*/int mins = tick\_time-\>tm\_min;/\* 61 \*//\* 62 \*/if(hours \< 10) {/\* 63 \*//\* other code \*//\* 64 \*/}/\* 65 \*/}
```

To observe the values of `hours` and `mins`, a breakpoint is set in this file at line 61:

```
(gdb) b main.c:61
Breakpoint 2 at 0x200204d6: file ../src/main.c, line 61.
```

> Use `info break` to see a list of all breakpoints currently registered. Each can be deleted with `delete n`, where `n` is the breakpoint number.

With this breakpoint set, use the `c` command to let the app continue until it encounters the breakpoint:

```
$ c
Continuing.
```

When execution arrives at the breakpoint, the next line will be displayed along with the state of the function's parameters:

```
Breakpoint 2, tick_handler (tick_time=0x20018770, units_changed=(SECOND_UNIT | MINUTE_UNIT))
    at ../src/main.c:62
62 if(hours < 10) {
```

The value of `hours` and `mins` can be found using the `info locals` command:

```
(gdb) info locals
hours = 13
mins = 23
```

GDB can be further used here to view the state of variables using the `p` command, such as other parts of the `tm` object beyond those being used to assign values to `hours` and `mins`. For example, the day of the month:

```
(gdb) p tick_time->tm_mday
$2 = 14
```

A backtrace can be generated that describes the series of function calls that got the app to the breakpoint using the `bt` command:

```
(gdb) bt
#0 segment_logic (this=0x200218a0) at ../src/drawable/segment.c:18
#1 0x2002033c in digit_logic (this=0x20021858) at ../src/drawable/digit.c:141
#2 0x200204c4 in pge_logic () at ../src/main.c:29
#3 0x2002101a in draw_frame_update_proc (layer=<optimized out>, ctx=<optimized out>)
    at ../src/pge/pge.c:190
#4 0x0802627c in ?? ()
#5 0x0805ecaa in ?? ()
#6 0x0801e1a6 in ?? ()
#7 0x0801e24c in app_event_loop ()
#8 0x2002108a in main () at ../src/pge/pge.c:34
#9 0x080079de in ?? ()
#10 0x00000000 in ?? ()
```

> Lines that include '??' denote a function call in the firmware. Building the app with `pebble build --debug` will disable some optimizations and can produce more readable output from GDB. However, this can increase code size which may break apps that are pushing the heap space limit.

## Fixing a Crash

When an app is paused for debugging, the developer can manually advance each statement and precisely follow the path taken through the code and observe how the state of each variable changes over time. This is very useful for tracking down bugs caused by unusual input to functions that do not adequately check them. For example, a `NULL` pointer.

The app code below demonstrates a common cause of an app crash, caused by a misunderstanding of how the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") stack works. The [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") is created in the `.load` handler, but this is not called until the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") is pushed onto the stack. The attempt to set the time to the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") by calling `update_time()` before it is displayed will cause the app to crash.

```
#include \<pebble.h\>static Window \*s\_window;static TextLayer \*s\_time\_layer;static void window\_load(Window \*window) {Layer \*window\_layer = window\_get\_root\_layer(window);GRect bounds = layer\_get\_bounds(window\_layer);s\_time\_layer = text\_layer\_create(bounds);text\_layer\_set\_text(s\_time\_layer, "00:00");text\_layer\_set\_text\_alignment(s\_time\_layer, GTextAlignmentCenter);layer\_add\_child(window\_layer, text\_layer\_get\_layer(s\_time\_layer));}static void update\_time() {time\_t now = time(NULL);struct tm \*tick\_time = localtime(&now);static char s\_buffer[8];strftime(s\_buffer, sizeof(s\_buffer), "%H:%M", tick\_time);text\_layer\_set\_text(s\_time\_layer, s\_buffer);}static void init() {s\_window = window\_create();window\_set\_window\_handlers(s\_window, (WindowHandlers) {.load = window\_load});update\_time();window\_stack\_push(s\_window, true);}static void deinit() {window\_destroy(s\_window);}int main() {init();app\_event\_loop();deinit();}
```

Supposing the cause of this crash was not obvious from the order of execution, GDB can be used to identify the cause of the crash with ease. It is known that the app crashes on launch, so the first breakpoint is placed at the beginning of `init()`. After continuing execution, the app will pause at this location:

```
(gdb) b init
Breakpoint 2 at 0x2002010c: file ../src/main.c, line 26.
(gdb) c
Continuing.

Breakpoint 2, main () at ../src/main.c:41
41 init();
```

Using the `step` command (or Enter key), the developer can step through all the statements that occur during app initialization until the crash is found (and the `app_crashed` breakpoint is encountered. Alternatively, `bt full` can be used after the crash occurs to inspect the local variables at the time of the crash:

```
(gdb) c
Continuing.

Breakpoint 1, 0x0804af6c in app_crashed ()
(gdb) bt full
#0 0x0804af6c in app_crashed ()
No symbol table info available.
#1 0x0800bfe2 in ?? ()
No symbol table info available.
#2 0x0800c078 in ?? ()
No symbol table info available.
#3 0x0804c306 in ?? ()
No symbol table info available.
#4 0x080104f0 in ?? ()
No symbol table info available.
#5 0x0804c5c0 in ?? ()
No symbol table info available.
#6 0x0805e6ea in text_layer_set_text ()
No symbol table info available.
#7 0x20020168 in update_time () at ../src/main.c:22
        now = 2076
        tick_time = <optimized out>
        s_buffer = "10:38\000\000"
#8 init () at ../src/main.c:31
No locals.
#9 main () at ../src/main.c:41
No locals.
#10 0x080079de in ?? ()
No symbol table info available.
#11 0x00000000 in ?? ()
No symbol table info available.
```

The last statement to be executed before the crash is a call to `text_layer_set_text()`, which implies that one of its input variables was bad. It is easy to determine which by printing local variable values with the `p` command:

```
Breakpoint 4, update_time () at ../src/main.c:22
22 text_layer_set_text(s_time_layer, s_buffer);
(gdb) p s_time_layer
$1 = (TextLayer *) 0x0 <__pbl_app_info>
```

In this case, GDB displays `0x0` (`NULL`) for the value of `s_time_layer`, which shows it has not yet been allocated, and so will cause `text_layer_set_text()` to crash. And thus, the source of the crash has been methodically identified. A simple fix here is to swap `update_time()` and [`window_stack_push()`](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_push "window\_stack\_push") around so that `init()` now becomes:

```
static void init() {// Create a Windows\_window = window\_create();window\_set\_window\_handlers(s\_window, (WindowHandlers) {.load = window\_load});// Display the Windowwindow\_stack\_push(s\_window, true);// Set the timeupdate\_time();}
```

In this new version of the code the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") will be pushed onto the stack, calling its `.load` handler in the process, and the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") will be allocated and available for use once execution subsequently reaches `update_time()`.


---


---

# Flash

Source: https://developer.repebble.com/pebbleos/docs/drivers/flash/

A flash is addressed by offsets from its first byte. Writes only clear bits, so a range is erased first; the class erases with as few sector and subsector erases as it can, skipping blank ones. `drivers/flash/README.md` describes the class core, its coredump mode, which relies on no OS service, and how NOR parts are described.

| 

 | 

 |
| --- | --- |
| 

Directory

 | 

`drivers/flash`

 |
| 

Header

 | 

`pbl/drivers/flash.h`

 |
| 

Kconfig

 | 

`CONFIG_FLASH`, enabled by the application

 |
| 

Role

 | 

`FLASH`

 |
| 

Sample

 | 

[Flash: Geometry and reads](https://developer.repebble.com/pebbleos/docs/samples/drivers/flash.md)

 |
| 

API

 | 

[API reference](https://developer.repebble.com/pebbleos/apidoc/d4/d72/group __drivers__ flash.html)

 |

## Drivers

| 

Driver

 | 

Compatible

 | 

Kconfig

 |
| --- | --- | --- |
| 

SPI NOR

 | 

`jedec,spi-nor`

 | 

`CONFIG_FLASH_SPI_NOR`

 |
| 

QEMU External Flash

 | 

`qemu,pebble-extflash`

 | 

`CONFIG_FLASH_QEMU`

 |
| 

POSIX External Flash

 | 

—

 | 

`CONFIG_FLASH_POSIX`

 |

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/flash.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/flash.md).


---


---

# Kernel

Source: https://developer.repebble.com/pebbleos/docs/kernel/

`kernel/` owns every RTOS primitive the firmware uses. The public API lives in `include/pbl/kernel/` and is the only threading interface the rest of the tree may use. The implementation is PebbleOS’s own.

## Topics

- [Threads](https://developer.repebble.com/pebbleos/docs/kernel/threads.md)
- [Syscalls](https://developer.repebble.com/pebbleos/docs/kernel/syscalls.md)
- [Interrupts](https://developer.repebble.com/pebbleos/docs/kernel/interrupts.md)
- [Time and delays](https://developer.repebble.com/pebbleos/docs/kernel/time.md)
- [Work queues](https://developer.repebble.com/pebbleos/docs/kernel/work.md)
- [Boot](https://developer.repebble.com/pebbleos/docs/kernel/boot.md)
- [Idle](https://developer.repebble.com/pebbleos/docs/kernel/idle.md)
- [Memory](https://developer.repebble.com/pebbleos/docs/kernel/memory.md)
- [Fatal errors and assertions](https://developer.repebble.com/pebbleos/docs/kernel/fatal.md)
- [Reboot and power-off](https://developer.repebble.com/pebbleos/docs/kernel/reboot.md)
- [Print](https://developer.repebble.com/pebbleos/docs/kernel/print.md)
- [Compiler abstraction](https://developer.repebble.com/pebbleos/docs/kernel/compiler.md)
- [Kernel internals](https://developer.repebble.com/pebbleos/docs/kernel/internals.md)

## Layout

```
block-beta
  columns 2
  api["Public API · include/pbl/kernel/<br/>threads, mutexes, semaphores, queues, poll, IRQs"]:2
  core["Kernel · kernel/<br/>scheduler, objects, ticks"]:2
  arm["Cortex-M port · kernel/arch/arm/<br/>context switch, SVC, MPU"] posix["Host port · kernel/arch/posix/<br/>native simulator, unit tests"]

  classDef app fill:#fa4a36,stroke:#fa4a36,color:#ffffff
  classDef system fill:#fd8a7c,stroke:#fd8a7c,color:#171717
  classDef base fill:#525252,stroke:#525252,color:#ffffff
  class api app
  class core system
  class arm,posix base
```

Next to the API, `include/pbl/kernel/` holds:

- `backend.h`: the private state each public object struct embeds;

- `compiler.h`: the [compiler abstraction](https://developer.repebble.com/pebbleos/docs/kernel/compiler.md);

- `section.h`: the placement of code and data in special sections.

## Objects

| 

Object

 | 

Struct

 | 

Static define

 |
| --- | --- | --- |
| 

Thread

 | 

`struct pbl_thread`

 | 

`PBL_THREAD_STACK_DEFINE` + `pbl_thread_create`

 |
| 

Mutex

 | 

`struct pbl_mutex`

 | 

`PBL_MUTEX_DEFINE`

 |
| 

Semaphore

 | 

`struct pbl_sem`

 | 

`PBL_SEM_DEFINE`

 |
| 

Message queue

 | 

`struct pbl_msgq`

 | 

`PBL_MSGQ_DEFINE`

 |
| 

Poll group

 | 

`struct pbl_poll_group`

 | 

`PBL_POLL_GROUP_DEFINE`

 |
| 

Work item

 | 

`struct pbl_work`

 | 

`PBL_WORK_DEFINE`

 |
| 

Delayed work item

 | 

`struct pbl_delayed_work`

 | 

`PBL_DELAYED_WORK_DEFINE`

 |
| 

Work queue

 | 

`struct pbl_workq`

 | 

`PBL_WORKQ_DEFINE`

 |

Conventions:

- Every object is a caller-owned struct; there is no create/destroy pair that hands out heap handles. A `PBL_*_DEFINE` is a complete static initialiser, so a defined object is usable before the scheduler starts and needs no init call. `pbl_*_init()` exists for objects that live in dynamically allocated memory.

- Blocking calls take a `pbl_timeout_t` (`PBL_NO_WAIT`, `PBL_FOREVER`, `PBL_MSEC()`, `PBL_TICKS()`). The struct type stops ticks/ms mix-ups.

- Return `int`: 0 on success, `-EAGAIN` on timeout, `-EBUSY` for `PBL_NO_WAIT`.

- No `_from_isr` variants: `pbl_in_isr()` picks the path and any needed context switch is requested inside the call.

- Mutexes are recursive with owner and lock-site tracking. Non-recursive intent is expressed with `pbl_mutex_assert_held(m, false)`.

- Priorities: higher is more urgent, `PBL_PRIO_IDLE` .. `PBL_PRIO_MAX`.

- Returning from a thread entry function ends the thread.

## Configuration

`kernel/Kconfig` holds the tick rate, the number of priorities, the NVIC priority levels the kernel uses, the thread limit, the TLS slot count and the stack alignment the MPU guard needs.

`kernel/arch/arm/Kconfig` describes the CPU: each SoC selects its core (`CPU_CORTEX_M4`, `CPU_CORTEX_M7`, `CPU_CORTEX_M33`, `CPU_STAR_MC1`) and features (`CPU_HAS_FPU`, `CPU_HAS_FPU_DOUBLE`), the core selects its architecture (`ARMV7_M`, `ARMV8_M_MAINLINE`) and the architecture its traits (`CPU_CORTEX_M_HAS_SPLIM`). The compiler flags and the MPU backend are derived from these symbols. Floating-point arguments go in FPU registers (`-mfloat-abi=hard`) unless `FP_SOFTFP_ABI` is selected, as the Pebble firmware does for its soft-float apps. QEMU boards pick the emulated core with `SOC_QEMU_PEBBLE_CORTEX_M4` or `SOC_QEMU_PEBBLE_CORTEX_M33`.

## Modules

The [API reference](https://developer.repebble.com/pebbleos/apidoc/d9/d7c/group__kernel.html) documents every kernel module.

## MCU and SoC

CPU core helpers (`pbl/mcu/`) wrap the architecture’s interrupt, cache, FPU and MPU control; `pbl/soc/` holds what is specific to one SoC family.

The API reference documents both: [MCU](https://developer.repebble.com/pebbleos/apidoc/dd/dcb/group__mcu.html) and [SoC](https://developer.repebble.com/pebbleos/apidoc/dd/def/group__soc.html).

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/kernel/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/kernel/index.md).


---


---

# Kernel internals

Source: https://developer.repebble.com/pebbleos/docs/kernel/internals/

`kernel/` implements `include/pbl/kernel`. It replaced a FreeRTOS shim; the comparison and benchmark sections below record how the two compared while both existed.

## Layout

```
sched.creadylists,tick,block/wake,idlethread,starttimer.ctimeoutqueueandtimersidle.cidlestates,withCONFIG\_CPU\_IDLEthread.cthreadlifecycleandprioritiesmutex.crecursivemutexwithpriorityinheritancesem.ccountingsemaphoremsgq.cmessagequeuepoll.cpollgroupirq.cnestableinterruptlockdebug.cthreadwalk,savedregisters,stackandrun-timestatskernel.htheinterfacebetweentheobjects,theschedulerandthearcharch/arch.hwhatanarchmustprovidearch/arm/Cortex-Mport:contextswitch,SVC,MPU,idlearch/posix/hostport:threadsarepthreads,timeisvirtual;fortestskernel\_test.hharnessentrypointsusedbytests/kernel
```

## Design

**Scheduling.** Fixed priorities, `CONFIG_KERNEL_NUM_PRIORITIES` of them, one FIFO ready list per priority and a bitmap picked with `clz`, so choosing the next thread is O(1). The choice is kept in `sched_next`, updated whenever a ready list changes, so a context switch only has to load it. Threads of equal priority round-robin on every tick (as FreeRTOS does with time slicing) and on `pbl_thread_yield()`. The running thread stays on its ready list; blocking removes it.

**Blocking.** Every object owns a `struct pbl_waitq`: a singly linked list ordered by priority, FIFO within a priority. `sched_block()` moves the current thread onto the object’s wait queue and the timeout list, requests a switch and drops the interrupt lock; it returns with the lock re-taken and the wake code. Semaphores and mutexes hand their token straight to the woken thread, so a wake is never spurious and a lower-priority giver cannot steal it back. Queues and poll groups wake one waiter and let it re-check.

**Timeouts.** One queue for blocked threads, sleeps and timers alike, sorted by absolute expiry in 64-bit ticks, so nothing wraps. The tick ISR expires its head, waking the thread or running the timer callback, and the idle thread asks it how long it may sleep. Insertion is O(n) in the number of pending timeouts, which on this firmware is a handful.

**Priority inheritance.** Single level: a waiter raises the owner to its own priority. Each thread keeps the list of the mutexes it holds, and runs at the higher of its base priority and the most urgent waiter of any of them, worked out again when it unlocks one and when a waiter gives up. A boosted thread is re-sorted in its ready list or wait queue.

**Interrupts.** The kernel’s own critical sections raise BASEPRI to the level of interrupt priority 0 with `arch_irq_lock()`, which returns the previous level for `arch_irq_unlock()` to restore: a few inline instructions, and nothing to keep count of. `pbl_irq_lock()` is that plus a nesting counter, for callers with nowhere to keep the key. Zero-latency ISRs, above that level, may not call the kernel. They take the most urgent level, above the configurable faults, as radio schedulers require. Object operations run under that lock; there is no separate scheduler lock inside the kernel. `pbl_sched_lock()` defers switches until unlocked.

**Idle.** The idle thread yields to other threads at its priority, then calls the arch idle hook with the ticks until the next timeout. The arch masks interrupts and hands over to the kernel’s idle, which either waits for the next tick or, with `CONFIG_CPU_IDLE`, picks one of the SoC’s idle states (`idle.c`) and reprograms the clock event device around it (see [Idle](https://developer.repebble.com/pebbleos/docs/kernel/idle.md)).

**Threads.** `struct pbl_thread` is caller-owned; the backend state lives in its `backend` member, first in the struct so the arch code can find the saved stack pointer at offset zero. Stacks are filled with a pattern at creation for the high-water mark. Returning from the entry function ends the thread. A thread suspended while blocked sees the blocking call fail with `-EINTR` when resumed; the process manager only suspends threads it is about to kill or resumes immediately.

**No allocation.** Nothing in the backend calls an allocator; `PBL_*_DEFINE` initialisers are complete and `pbl_kernel_init()` returns at once.

## Cortex-M arch

The saved context keeps the layout of the FreeRTOS port: CONTROL, r4-r11, PSPLIM on ARMv8-M, EXC\_RETURN, then the hardware frame, with s16-s31 in between when the FP context is active. Core dumps and the fault handler read that layout unchanged. PendSV saves the context, makes `sched_next` the current thread under BASEPRI, rewrites the four per-thread MPU regions through the RBAR alias registers and restores. Supervisor calls keep the port’s numbers: 0 starts the scheduler, 1 yields, 2 raises privilege. SVC 2 is honoured only from a syscall stub in `.syscall_text` or from the return of an `pbl_user_call()` callback. For a syscall it copies the exception frame onto the thread’s syscall stack when it was created with one, records the caller’s stack pointer and return address in the thread, and points the return at the code that drops privilege again (`kernel/arch/arm/syscall.c`).

The vector table (`kernel/arch/arm/vector_table.c`) is a constant array in `.isr_vector`. `PBL_LISTIFY()` expands its `CONFIG_NUM_IRQS` slots to `pbl_isr_<n>`, each a weak alias of `arch_irq_spurious()` that `PBL_IRQ_CONNECT()` or `PBL_IRQ_DIRECT()` overrides with a strong definition, `n` being the line’s `PBL_SOC_IRQN_<line>`. Each binding also drops a `{irq, prio}` record into the `irq_prio` iterable section, which `pbl_irq_init()` walks to program the NVIC after pointing VTOR at the table. With `CONFIG_ARCH_VECTOR_TABLE_RAM`, selected by SoCs whose vector fetches from flash bypass the cache, VTOR points at a copy of the table in RAM instead. A weak default never pulls an object out of a static library, so a binding inside a `stlib` library only takes effect when something else in the same object is referenced.

`pbl_cur` is privileged kernel data, which PendSV sets with a plain store. `pbl_thread_current()` and `pebble_task_get_current()` also run unprivileged inside apps, so the port keeps `arch_cur_user` in `.kernel_unpriv_ro_bss`, the firmware’s unprivileged-readable kernel data: the last thread that ran unprivileged, which is what `pbl_thread_current()` returns to unprivileged code. Writing that section goes through the MPU on ARMv8-M, as `pbl_mpu_user_ro_write()` does, so PendSV only does it when switching to an unprivileged thread other than the last one, and a thread sets it when it first drops privilege.

## POSIX arch and tests

Each kernel thread is a pthread; exactly one runs at a time, and control passes when the kernel would switch. Interrupts are simulated: a test wraps calls in `pbl_test_isr_enter()`/`exit()` and delivers ticks with `pbl_test_tick()`. When every thread is blocked, the idle hook jumps the clock to the next timeout. This makes the scheduling decisions exactly reproducible, so `tests/kernel/test_kernel.c` can assert trace strings such as “lhLHMd” for the priority-inheritance scenario.

## Compared with other kernels

| 

 | 

FreeRTOS (fork)

 | 

NuttX

 | 

ThreadX

 | 

Native

 |
| --- | --- | --- | --- | --- |
| 

Ready queue

 | 

list per priority, `clz` optional

 | 

list per priority

 | 

bitmap + list

 | 

bitmap + list

 |
| 

Time slicing

 | 

per tick

 | 

configurable

 | 

per thread

 | 

per tick

 |
| 

Timeouts

 | 

two delayed lists

 | 

wdog list

 | 

per-timer wheel

 | 

single absolute list

 |
| 

Wait queues

 | 

priority ordered

 | 

priority ordered

 | 

FIFO or priority

 | 

priority ordered

 |
| 

Mutex PI

 | 

single level

 | 

multi level

 | 

single level

 | 

single level

 |
| 

Sem/mutex wake

 | 

wake, retry

 | 

handoff

 | 

handoff

 | 

handoff

 |
| 

Static objects

 | 

since v9

 | 

no

 | 

yes

 | 

yes

 |
| 

Idle

 | 

idle task hook

 | 

tickless

 | 

tickless

 | 

idle thread + SoC hook

 |
| 

Stack overflow

 | 

pattern / MPU guard

 | 

canary

 | 

analysis

 | 

PSPLIM (v8-M), MPU guard, pattern

 |
| 

Thread exit

 | 

must not return

 | 

returns

 | 

returns

 | 

returns

 |

What was taken from where:

- Direct handoff on semaphores and mutexes (ThreadX, NuttX). Removes the give-then-retry race and the spurious wakeups the fork’s queue-based semaphores have.

- Priority-ordered wait queues with FIFO within a priority (everyone).

- Completed static initialisers, so nothing has to run before objects are usable.

- A poll group that scans members from a rotating cursor, for fairness, and no rule about draining members only through the group, which the FreeRTOS queue set imposes and which this firmware’s event loop tiptoes around.

- Threads may return from their entry function (everyone but FreeRTOS).

- Saved registers of the running thread are read from its live exception frame when asked from an ISR, so the task watchdog reports the real stuck PC instead of a stale context (a FreeRTOS limitation here).

- Thread struct reuse is checked: creating a thread in a struct whose previous thread is still alive asserts.

Not done, on purpose or for later:

- Multi-level priority inheritance (NuttX). The firmware never nests locks deeply enough for it to matter, and the fork did not have it either.

- Timer wheels (ThreadX) or delta lists for timeouts. The pending timeout count here is small; an O(n) insert keeps the code obvious.

- Run-time statistics in cycles from the DWT counter instead of ticks. QEMU has no DWT, so it is left for a board with one.

- Per-thread preemption threshold (ThreadX) and memory domains. The MPU regions stay per thread as the firmware defines them today.

- Multicore. Everything assumes one CPU.

## Benchmarks

The numbers below come from a throwaway micro-benchmark harness that ran in place of KernelMain on QEMU; it is not kept in the tree. Times came from the tick counter refined with the SysTick down-counter, so they are QEMU virtual time: only the relative numbers between the two backends on the same board mean anything.

Results in ns per iteration (2026-09-02, `-Os`, all boot services still running in the background):

| 

Benchmark

 | 

gabbro shim

 | 

gabbro native

 | 

flint shim

 | 

flint native

 |
| --- | --- | --- | --- | --- |
| 

irq\_lock\_unlock

 | 

151

 | 

142

 | 

82

 | 

102

 |
| 

mutex\_lock\_unlock (uncontended)

 | 

927

 | 

413

 | 

610

 | 

283

 |
| 

sem\_give\_take (no wait)

 | 

658

 | 

347

 | 

398

 | 

247

 |
| 

msgq\_put\_get (4 bytes, no wait)

 | 

723

 | 

602

 | 

458

 | 

341

 |
| 

yield\_switch (two equal-priority threads)

 | 

10869

 | 

11323

 | 

10756

 | 

10588

 |
| 

sem\_pingpong (round trip, two switches)

 | 

28647

 | 

23715

 | 

26421

 | 

21401

 |
| 

msgq\_pingpong (round trip)

 | 

30805

 | 

25265

 | 

26433

 | 

22376

 |
| 

poll\_wake (three-queue group, one wake)

 | 

29109

 | 

24520

 | 

25681

 | 

23205

 |
| 

irq\_to\_thread (pended IRQ to waiting thread)

 | 

2000

 | 

1620

 | 

1384

 | 

1244

 |
| 

thread\_create\_exit

 | 

33149

 | 

24441

 | 

29712

 | 

21871

 |
| 

sleep\_1\_tick

 | 

997605

 | 

1001495

 | 

998345

 | 

996250

 |

Reading the numbers:

- Uncontended primitives are 1.2x to 2.2x faster natively. The shim pays for the FreeRTOS queue machinery plus the wrapper, the native objects are a counter or a byte ring with an owner pointer.

- Anything that context switches is dominated by PendSV plus the MPU reprogramming and the QEMU cost of the exception itself, so the two backends land within 20% of each other. `yield_switch` is the same code path in both and shows the noise floor of the method: about 5%.

- `sleep_1_tick` is a sanity check that the tick source runs at `CONFIG_KERNEL_TICK_HZ`.

- `thread_create_exit` sleeps a tick every 16 iterations (excluded from the measurement) so that FreeRTOS’s idle task can reclaim deleted TCBs; the kernel needs no reclamation since the thread object is static.

Code size of the kernel library alone (`arm-none-eabi-size`, `-Os`):

| 

Board

 | 

FreeRTOS shim + FreeRTOS

 | 

Native

 |
| --- | --- | --- |
| 

qemu\_gabbro (Cortex-M33)

 | 

12541 text / 57 data / 744 bss

 | 

4725 text / 0 data / 1218 bss

 |
| 

qemu\_flint (Cortex-M4)

 | 

12403 text / 57 data / 744 bss

 | 

4725 text / 0 data / 1218 bss

 |

The native bss is mostly the 1 KiB idle stack; the shim’s idle task stack comes out of the FreeRTOS heap instead.

## Verification

- `tests/kernel/test_kernel`: 18 host tests on the POSIX arch.

- qemu\_gabbro and qemu\_flint: boot to the watchface, launch an app from the launcher and back out, a gdb breakpoint sweep on every assert and fault entry point, and the benchmark suite. Not yet run on real hardware.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/kernel/internals.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/kernel/internals.md).


---


---

# Thevenin

Source: https://developer.repebble.com/pebbleos/docs/libraries/fuel_gauge/models/thevenin/

`FUEL_GAUGE_THEVENIN` estimates the SOC with an extended Kalman filter over a Thevenin equivalent circuit: the cell’s \(R\_0\) in series with one RC polarization pair. Coulomb counting predicts the SOC, and the measured terminal voltage corrects it, so the estimate doesn’t drift with current errors nor jump with the load.

## Model

The cell is an equivalent circuit: the OCV of the [cell](https://developer.repebble.com/pebbleos/docs/libraries/fuel_gauge/introduction.md#fuel-gauge-cell), in series with its resistor \(R\_0\) and one resistor-capacitor pair \(R\_1 \parallel C\_1\).

![OCV source in series with R0 and the R1 parallel C1 pair](https://developer.repebble.com/pebbleos/docs/images/thevenin_circuit.svg)
_Thevenin equivalent circuit of the cell, with the current \(i\) positive when discharging._

With \(z\) the SOC (0 to 1), \(i\) the current (positive when discharging), \(Q\) the capacity in coulombs and \(v\_1\) the voltage across the RC pair, the terminal voltage \(v\) follows

 \[\begin{split}\begin{aligned} \dot z &= -\frac{i}{Q} \\ \dot v\_1 &= -\frac{v\_1}{\tau\_1} + \frac{i}{C\_1}, \qquad \tau\_1 = R\_1 C\_1 \\ v &= \mathrm{OCV}(z) - v\_1 - R\_0\, i \end{aligned}\end{split}\]

\(R\_1 \parallel C\_1\) is the slower polarization (charge transfer and diffusion). It builds up under load and relaxes with the time constant \(\tau\_1\) once the load is removed. Without the pair (\(R\_1 = 0\)), the model is \(R\_0\) alone.

A single RC pair keeps the model small and its fit well conditioned. Dynamics much faster than the sample interval can’t be resolved anyway, so more pairs only pay off with faster sampling.

### Discretization

Samples come at times \(t\_k\), with \(\Delta t\_k = t\_k - t\_{k-1}\). The current \(i\_k\) is a single sample taken at \(t\_k\), and it is held over the whole interval \((t\_{k-1}, t\_k]\). For a constant current, the RC equation has the exact solution

 \[v\_{1,k} = a\_k\, v\_{1,k-1} + R\_1 (1 - a\_k)\, i\_k, \qquad a\_k = e^{-\Delta t\_k / \tau\_1}\]

and coulomb counting gives

 \[z\_k = z\_{k-1} - \frac{i\_k\, \Delta t\_k}{Q}.\]

The estimator and the fit use these same equations, so a model fitted on bench logs behaves the same way in the firmware, whatever the sample interval.

### Temperature

Resistances grow as the cell gets colder. Both \(R\_0\) and \(R\_1\) are scaled by

 \[s(T) = e^{\kappa\,(25 - T)}\]

with \(T\) in °C, clamped to -20..60 °C, and \(\kappa\) the resistance temperature coefficient. The OCV and the capacity don’t depend on temperature.

## Filter

The estimator is an extended Kalman filter over the state \(x = [z, v\_1]^T\) and its covariance \(P\). Each measurement \((v\_k, i\_k, T\_k)\) goes through a prediction and a correction.

**Predict** (coulomb counting), with \(g\_k\) the sensitivity of the state to the current:

 \[\begin{split}\begin{aligned} x\_k^- &= \begin{bmatrix} z\_{k-1} \\ a\_k\, v\_{1,k-1} \end{bmatrix} + g\_k\, i\_k, \qquad g\_k = \begin{bmatrix} -\Delta t\_k / Q \\ R\_1 s(T\_k) (1 - a\_k) \end{bmatrix} \\ P\_k^- &= F\_k P\_{k-1} F\_k^T + g\_k g\_k^T \sigma\_i^2, \qquad F\_k = \begin{bmatrix} 1 & 0 \\ 0 & a\_k \end{bmatrix} \end{aligned}\end{split}\]

The process noise comes only from the current error \(\sigma\_i\) (`current_noise`). Both states are driven by the same current, so its covariance is the outer product of \(g\_k\) with itself. \(\sigma\_i\) is how far the single sample \(i\_k\) can be from the true average current of the interval. With sparse samples and a bursty load, this dominates over the error of the current measurement itself.

**Correct** (voltage). The predicted terminal voltage and its linearization:

 \[\hat v\_k = \mathrm{OCV}(z\_k^-) - v\_{1,k}^- - R\_0\, s(T\_k)\, i\_k, \qquad H\_k = \begin{bmatrix} \mathrm{OCV}'(z\_k^-) & -1 \end{bmatrix}\]

 \[\begin{split}\begin{aligned} e\_k &= v\_k - \hat v\_k \\ S\_k &= H\_k P\_k^- H\_k^T + \sigma\_v^2 \\ K\_k &= P\_k^- H\_k^T / S\_k \\ x\_k &= x\_k^- + K\_k\, e\_k \\ P\_k &= P\_k^- - K\_k S\_k K\_k^T \end{aligned}\end{split}\]

\(e\_k\) is how far the measured voltage is from the predicted one, and \(S\_k\) its expected variance. \(\sigma\_v\) (`voltage_noise`) covers the voltage measurement error and the model error.

How much the correction moves the SOC depends on the OCV slope \(\mathrm{OCV}'\), but the gain on \(z\) isn’t proportional to it. Ignoring \(v\_1\), the gain is \(K\_z = P\_{zz}\,\mathrm{OCV}' / (\mathrm{OCV}'^2 P\_{zz} + \sigma\_v^2)\): it first rises with the slope, then falls as \(1/\mathrm{OCV}'\) where the curve is steep, since there a voltage error is a small SOC error. What rises with the slope is \(H K\), the fraction of the voltage error \(e\_k\) the correction removes. With \(\sqrt{P\_{zz}} = 2\%\) and \(\sigma\_v = 15\) mV, on the OCV curve of a small Li-po cell charged to 4.45 V:

| 

Where

 | 

\(\mathrm{OCV}'\) (V)

 | 

\(K\_z\) (1/V)

 | 

\(H K\)

 |
| --- | --- | --- | --- |
| 

plateau, 7.5-10%

 | 

0.43

 | 

0.58

 | 

0.25

 |
| 

near full, 95-100%

 | 

1.1

 | 

0.62

 | 

0.68

 |
| 

near empty, 0-1%

 | 

26.6

 | 

0.038

 | 

1.00

 |

So on the flat plateau the filter mostly keeps the coulomb count, and where the curve is steep it follows the voltage almost entirely. Current gain and offset errors, which make pure coulomb counting drift without bound, are corrected continuously.

**Charge complete.** When the charger terminates, the SOC is set to 1 with a small uncertainty.

## Parameters

`struct pbl_fuel_gauge_estimator` holds them. In the firmware they come from Kconfig, through `PBL_FUEL_GAUGE_ESTIMATOR_KCONFIG`:

| 

Parameter

 | 

Kconfig

 |
| --- | --- |
| 

\(R\_1\)

 | 

`FUEL_GAUGE_THEVENIN_RC_MILLIOHM`

 |
| 

\(\tau\_1\)

 | 

`FUEL_GAUGE_THEVENIN_RC_TAU_MS`

 |
| 

\(\kappa\)

 | 

`FUEL_GAUGE_THEVENIN_R_TEMP_COEFF_PPM`

 |
| 

\(\sigma\_v\)

 | 

`FUEL_GAUGE_THEVENIN_VOLTAGE_NOISE_UV`

 |
| 

\(\sigma\_i\)

 | 

`FUEL_GAUGE_THEVENIN_CURRENT_NOISE_UA`

 |

[Characterization](#fuel-gauge-characterization) below describes how \(R\_1\), \(\tau\_1\) and \(\kappa\) are measured and fitted, together with the cell.

## Limitations

- The OCV is modelled at 25 °C, and the capacity doesn’t depend on temperature. Only the resistances do.

- \(R\_0\) and \(R\_1\) don’t depend on the SOC, while those of a real cell rise near empty. Close to empty, the model then underestimates the drop under load.

- There is no OCV hysteresis between charge and discharge. The fitted curve sits between the two branches when the logs include charging.

- Capacity fade with aging is not tracked.

## Characterization

This section describes how to measure a cell and fit this model to it: what to measure, with which instrument, and how to check the result. Models come only from our own measurements. The method doesn’t depend on an instrument; [Characterization tools](https://developer.repebble.com/pebbleos/docs/libraries/fuel_gauge/tools.md) has the tools that implement it.

The flow is:

1. Charge the cell as the product does, rest it, and discharge it in pulses down to the cutoff, logging voltage, current and temperature.

2. Fit the model to the log with `tools/fuel_gauge/fuel_gauge.py fit`, which writes a model file and prints the board’s battery node properties and Kconfig defaults.

3. Check it, with `fuel_gauge.py replay` on the bench log, then on a second cell or on logs from the device.

### Full and empty

The model’s SOC runs from 0 to 1 between two points that the procedure defines, so they have to be the product’s.

- **Full** (\(z = 1\)) is where the charger terminates. Charge with the product’s charge profile: the same termination voltage, charge current and termination current as the device (the battery node in the board’s devicetree). A different profile moves “full” and changes the capacity.

- **Empty** (\(z = 0\)) is where the discharge stops: the cutoff voltage, under the load of the last pulses. The estimator reports 0% at \(z = 0\), and the battery service treats 0% while unplugged as critical, so the cutoff defines where the device reports empty. Choosing it is a product decision: a lower cutoff gives more runtime, a higher one leaves more margin before the cell’s protection or the PMIC’s brownout.

The capacity \(Q\) is the charge delivered between these two points, at the procedure’s discharge rates.

### Instrument

The procedure needs a programmable load and a charger (or a way to swap between them), and logs of the following, with the reasons:

![Cell with a current sense in series to a charger or load, 4-wire voltage](https://developer.repebble.com/pebbleos/docs/images/measurement_setup.svg)
_sense at its terminals and a temperature sensor, all read by a logger

Measurement setup. The force path runs through the current sense to the charger or load, while the voltage is sensed separately at the cell terminals. Voltage, current and temperature are logged together._

- **Voltage at the cell.** Everything between the cell and the voltage sense point ends up in \(R\_0\). Use 4-wire sensing at the cell terminals, or measure the fixture’s resistance \(R\_\text{fixture}\) between the cell and the sense point. The device measures at its own PMIC, through its own path \(R\_\text{device path}\), so the model’s resistance is

- **Current, with a known error.** The fit takes the SOC from coulomb counting, so a current error becomes a capacity error, and through it an error on the SOC of every OCV point. With a gain error \(\epsilon\_i\) and an offset \(i\_\text{off}\) over a test of length \(T\):

- **Sample rate** of about 1 Hz. The fit sees \(R\_0\) in the voltage step at each pulse edge and \(\tau\_1\) in the relaxation after it, which takes tens of seconds; the samples have to resolve both.

- **Temperature** of the cell, or at least of the ambient, since the resistances depend on it. Characterize at a stable temperature, away from heat sources.

### Test profile

A constant-current discharge can’t separate the OCV from the resistive drops: at a constant \(i\), \(R\_0 i\) and \(R\_1 i\) are just offsets on the OCV. Pulses with rests make every parameter visible:

![../../../../_images/fuel-gauge-pulse.svg](https://developer.repebble.com/pebbleos/docs/images/fuel-gauge-pulse.svg)

- The **step** at each pulse edge is \(R\_0\, s(T)\, \Delta i\).

- The **relaxation** after a pulse of current \(i\) and length \(t\_p\) is

- The **end of each rest** is close to the OCV at that SOC, as long as the relaxation has died out.

The profile’s parameters, and what sets them:

| 

Parameter

 | 

Default

 | 

Why

 |
| --- | --- | --- |
| 

Initial rest

 | 

30 min

 | 

The log has to start from a full cell at rest: right after charging, the polarization of the CV phase is still relaxing.

 |
| 

Pulse depth

 | 

2% of \(Q\)

 | 

Each pulse gives one OCV point, so 2% gives about 50, at least two per interval of a 21-25 point OCV grid. Shallower pulses lengthen the test.

 |
| 

Pulse rate

 | 

0.5C

 | 

The step \(R\_0 \Delta i\) has to stand well above the voltage resolution (about 100 mV for a 70 mAh cell with a 3 Ω \(R\_0\)), without heating the cell.

 |
| 

Pulse length

 | 

depth / rate, 144 s

 | 

At least about \(\tau\_1\), so the RC pair charges enough for its relaxation to show.

 |
| 

Rest

 | 

until relaxed

 | 

See below.

 |
| 

Tail

 | 

quarter rate, 4× long

 | 

Near the cutoff, from 0.2 V above it under load: a lighter load draws more charge before the cutoff, closer to the device’s.

 |

**Rest criterion.** A rest should end once the remaining relaxation is below the error the OCV points can tolerate. For an exponential, the voltage still to relax is \(\tau\_1\, |dv/dt|\), so with \(\tau\_1\) up to 200 s, leaving less than 1 mV takes \(|dv/dt| \< 5\) µV/s, about 0.3 mV/min. Measure the slope over a few minutes, as it is below the voltage resolution over a single second. An instrument that can’t end a step on a condition needs a fixed rest long enough for the slowest expected \(\tau\_1\): 15 minutes is 4.5 to 9 time constants for \(\tau\_1\) of 100 to 200 s, and about 14 for 65 s.

The discharge takes about 15 hours, plus the charge.

### Fit

```
python tools/fuel_gauge/fuel_gauge.py fit mycell_25c.csv --name mycell -o mycell.json \--grid 0 0.01 0.02 0.03 0.05 0.08 0.1 0.15 0.2 0.25 0.3 0.35 0.4 0.45 \0.5 0.55 0.6 0.65 0.7 0.75 0.8 0.85 0.9 0.95 1
```

The capacity, \(R\_0\) and the OCV curve go in the board’s `simple-battery` node (`charge-full-design-microamp-hours`, `factory-internal-resistance-micro-ohms` and `ocv-capacity-table-0`). The RC pair and the temperature coefficient go in the board’s `Kconfig.defconfig`, as defaults of `FUEL_GAUGE_THEVENIN_RC_MILLIOHM`, `FUEL_GAUGE_THEVENIN_RC_TAU_MS` and `FUEL_GAUGE_THEVENIN_R_TEMP_COEFF_PPM` under `if FUEL_GAUGE_THEVENIN`, so they only apply where the model is used. The devicetree takes the OCV curve in whole percents, so the grid points must be whole percents too.

By default each log starts full (`--start-soc 1`), and the first log ends empty (`--end-soc 0`), which defines the capacity. `--capacity-ah` sets it instead. The fit prints the parameters, the voltage residual, and a warning for any SOC range the logs don’t cover. `fit --help` has the options.

To fit the temperature coefficient, run the procedure at other temperatures too (e.g. 5 °C and 40 °C, in a climate chamber) and pass all logs to `fit`. The first log defines the capacity, so put the 25 °C one first.

#### Known SOC path

The fit needs the SOC at every sample, which coulomb counting provides when the log starts from a known state:

 \[z\_k = z\_0 - \frac{1}{Q} \sum\_{m \le k} i\_m\, \Delta t\_m.\]

A log that starts full (\(z\_0 = 1\)) and ends at the cutoff (\(z\_\text{end} = 0\)) defines the capacity:

 \[Q = \frac{\sum\_k i\_k\, \Delta t\_k}{z\_0 - z\_\text{end}}.\]

#### Linear least squares

For a fixed \(\tau\_1\) and \(\kappa\), the terminal voltage is linear in all the other unknowns. Writing the OCV as linear interpolation over a grid of SOC points \(z\_1 \< \dots \< z\_n\),

 \[\mathrm{OCV}(z\_k) = \sum\_j w\_j(z\_k)\, \mathrm{OCV}\_j\]

where \(w\_j\) are hat functions (each sample has at most two non-zero weights), the model becomes

 \[v\_k = \sum\_j w\_j(z\_k)\, \mathrm{OCV}\_j - R\_0\, s(T\_k)\, i\_k - R\_1\, \ell\_k\]

with \(\ell\) the first-order lag of the [discretization](#fuel-gauge-discretization), \(\ell\_k = a\_k \ell\_{k-1} + (1 - a\_k)\, s(T\_k)\, i\_k\). Stacking all \(N\) samples gives an overdetermined linear system \(A\theta \approx v\) in \(\theta = [\mathrm{OCV}\_1 \dots \mathrm{OCV}\_n, R\_0, R\_1]\).

Three constraints make the solution physical:

- **Increasing OCV.** The OCV points are written as a base voltage plus steps, \(\mathrm{OCV}\_j = u\_1 + \sum\_{m=2}^{j} u\_m\), i.e. \(\mathrm{OCV} = T u\) with \(T\) a lower-triangular matrix of ones, and every step \(u\_m \ge 0.1\) mV. The estimator requires a strictly increasing curve, and a non-increasing one would make the SOC ambiguous.

- **Non-negative resistances** , \(R\_0, R\_1 \ge 0\).

- **Smoothness.** A penalty \(\lambda \lVert D\_2 T u \rVert^2\) on the second difference of the OCV fills SOC ranges without data and damps noise, with \(\lambda = \text{smoothing}^2 N / n\) (`--smoothing`). The data term grows with \(N\), so scaling \(\lambda\) with it keeps the penalty’s effect independent of the log length.

#### Nonlinear parameters

\(\tau\_1\) and \(\kappa\) enter nonlinearly. For each candidate, the linear problem is solved and its residual kept (variable projection), so the outer search only explores one or two dimensions:

- \(\tau\_1\): bounded 1-D minimization of the mean squared residual over \(\ln \tau\_1 \in [\ln 5, \ln 5000]\) s.

- \(\kappa\): when the logs span at least 10 °C, a bounded 1-D minimization over \([0, 0.08]\) 1/°C, each candidate with its best \(\tau\_1\). Otherwise it is fixed at 0.03 1/°C, a typical value for Li-ion cells.

#### Grid

The default grid is 21 evenly spaced points (`--grid-points`, or `--grid` for explicit points). The OCV bends sharply near empty, so a grid denser there, like above, fits the end of the discharge noticeably better. Grid points that no sample falls next to are reported, since their OCV comes only from the smoothness penalty.

### Validate

- **Residual.** Around 5-10 mV RMS is a good fit. Large maximum residuals tend to sit at the very end of the discharge, where the OCV bends sharply; a denser grid there helps.

- **Coverage warnings.** An SOC range without data means the procedure didn’t reach it, typically near full (charge not completing) or near empty (cutoff too high).

- **Parameters.** \(R\_0\) and \(R\_1\) of a few hundred milliohms up to a few ohms are normal for small cells, \(\tau\_1\) of tens to a few hundred seconds.

- **Replay.** `replay --start-soc 1` runs the firmware estimator over the log and compares it against coulomb counting:

`synth` simulates the bench procedure on an existing model, quarter-rate tail included, which shows how well a profile identifies the parameters without running it:

```
python tools/fuel_gauge/fuel_gauge.py synth mycell.json synth.csv --lsb 0.0049
python tools/fuel_gauge/fuel_gauge.py fit synth.csv --name test -o fit.json
```

On simulated device usage (one sample a minute of a 1 mA load with 20 mA bursts, 5 mV voltage resolution), a model that matches the cell keeps the SOC within about 1%. That still holds with a ±10% current gain error or a ±0.3 mA offset. A start 20% off converges within minutes. On a real cell, the model error dominates, so the fit residual is the number to watch.

### Limitations of the method

- **Resistances from discharge pulses.** \(R\_0\) and \(R\_1\) are fitted on 0.5C discharge pulses, and the model uses them for charging at up to 1C too. Charge and discharge resistances differ, and so may the resistance at other rates, and the fixture resistance adds to the fitted \(R\_0\) unless it is measured. The model’s \(R\_0\) is the one to check on device charge logs.

- **Constant resistances.** \(R\_0\) and \(R\_1\) are fitted as one value over the whole SOC range, while a real cell’s rise near empty, so the fit there trades resistance error for OCV error.

- **One temperature.** Without logs at several temperatures, \(\kappa\) is the default 0.03 1/°C.

- **No hysteresis.** The procedure only discharges. The OCV after charging sits slightly higher than after discharging; the model has a single curve.

- **Rate-dependent capacity.** The capacity is what the profile draws down to the cutoff. A lighter load gets a little more out of the cell; the low-current tail reduces the difference.

- **Aging.** One fresh cell is measured, and capacity fade isn’t modelled.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/libraries/fuel\_gauge/models/thevenin.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/libraries/fuel_gauge/models/thevenin.md).


---


---

# Transports

Source: https://developer.repebble.com/pebbleos/docs/subsystems/pp/transports/

A transport carries sessions over a link. It implements `struct pbl_pp_transport` (`include/pbl/pp/transport.h`) and lives in `subsys/pp/transports/`:

| 

Transport

 | 

Kconfig

 | 

Link

 | 

Driven by

 | 

Priority

 | 

Shared

 |
| --- | --- | --- | --- | --- | --- |
| 

GATT (PPoGATT)

 | 

`PP_TRANSPORT_GATT`

 | 

The phone’s PPoGATT service over BLE

 | 

The kernel LE client

 | 

2

 | 

no

 |
| 

Console

 | 

`PP_TRANSPORT_CONSOLE`

 | 

Frames on the serial console

 | 

The console

 | 

1

 | 

yes

 |

An application enables the ones it uses; the firmware enables each with the link it uses. The code that drives the link calls the transport through its header in `include/pbl/pp/transports/`.

PPoGATT builds on the Bluetooth stack and the GATT service clients alone. The application tells it when the phone connects and goes, and configures it once with `pbl_pp_gatt_configure()`: the serial number sent to the phone, and the function that applies the connection response time a session asks for. In the firmware, `pebble/services/bluetooth/gateway.c` does.

## Contract

```
sequenceDiagram
  participant D as Link driver
  participant T as Transport
  participant S as Session
  D->>T: link up
  T->>S: pbl_pp_session_open(transport, destination)
  opt peer known up front
    T->>S: pbl_pp_session_set_capabilities()
  end
  loop while the link is up
    D->>T: received bytes
    T->>S: pbl_pp_session_receive()
    S-->>T: send_next(session), on the main thread
    T->>S: pbl_pp_session_send_queue_length() / _copy() / _peek()
    T->>D: send
    D->>T: delivered
    T->>S: pbl_pp_session_send_queue_consume()
  end
  D->>T: link down
  T->>S: pbl_pp_session_close()
```

A transport:

- Opens a session once its link can carry messages, with its destination. Opening a session may close another transport’s session through its `close` callback.

- Feeds every received byte to `pbl_pp_session_receive()`, from one context at a time.

- Drains the send queue when `send_next` runs. It may leave data queued, for instance while waiting for acknowledgments, and calls `pbl_pp_session_send_next()` to be called again.

- Consumes only what the peer has received: the queue holds the bytes until then, so they can be sent again.

- Closes the session when the link goes down; queued data is dropped.

| 

Field

 | 

 |
| --- | --- |
| 

`name`

 | 

For logs

 |
| 

`priority`

 | 

Which system session `pbl_pp_session_get_system()` prefers

 |
| 

`shared`

 | 

Whether its system sessions coexist with others

 |
| 

`send_next`

 | 

Mandatory

 |
| 

`close`

 | 

Close a session for a new system session; NULL if the watch cannot close it, which then refuses new system sessions

 |
| 

`reset`

 | 

Reset a session on request, see `pbl_pp_session_reset()`; NULL if not supported

 |
| 

`set_responsiveness`

 | 

Apply a connection response time; NULL if the transport has no such notion

 |

Callbacks get the session, not the transport’s context, and may run after the transport has closed it: the transport looks the session up among its own, under its own lock, and ignores calls for sessions it no longer owns. See the locking rules in [Pebble protocol](https://developer.repebble.com/pebbleos/docs/subsystems/pp.md).

### Adding a transport

A new transport, for instance over TCP/IP, implements the callbacks above and calls the session API; nothing else changes. Who may open a session is the only access control: a session reaches every endpoint, including firmware updates and the factory registry. A transport whose link anyone can reach, such as a network socket, must authenticate the Pebble mobile app before it opens a session.

## GATT (PPoGATT)

PPoGATT carries the Pebble protocol over BLE GATT, with ordering, acknowledgments and retransmission on top of unacknowledged GATT writes and notifications. A PPoGATT service is one session, and only the Pebble mobile app may host one: services of other apps are refused.

It has two roles:

| 

Role

 | 

GATT server

 | 

Data from watch to phone

 | 

Data from phone to watch

 |
| --- | --- | --- | --- |
| 

Forward

 | 

The phone

 | 

Write without response

 | 

Notification

 |
| 

Reversed

 | 

The watch

 | 

Notification

 | 

Write without response

 |

In the forward role the watch is a client of the phone’s service, found during service discovery. In the reversed role the watch hosts the service (`PP_TRANSPORT_GATT_REVERSED`) and the phone is its client. Once the phone starts a reversed handshake on a connection, it takes over from forward PPoGATT on that connection.

### Service

| 

Characteristic

 | 

 |
| --- | --- |
| 

Meta

 | 

Read: the server’s versions, its app’s UUID and the session type

 |
| 

Data

 | 

PPoGATT packets in both directions

 |

The meta characteristic holds:

| 

Offset

 | 

Size

 | 

Field

 |
| --- | --- | --- |
| 

0

 | 

1

 | 

Minimum PPoGATT version

 |
| 

1

 | 

1

 | 

Maximum PPoGATT version

 |
| 

2

 | 

16

 | 

App UUID: the system UUID, that of the Pebble mobile app

 |
| 

18

 | 

1

 | 

Session type: 0 system, 1 hybrid

 |

The watch speaks version 1 only, and ignores servers whose versions do not include it, whose meta is shorter or whose UUID is not the system UUID. The session is hybrid if the session type says so, and a system session otherwise.

### Packets

Each GATT write or notification is one packet, a 1-byte header followed by the payload:

| 

Bits

 | 

Field

 |
| --- | --- |
| 

0-2

 | 

Type

 |
| 

3-7

 | 

Sequence number, modulo 32

 |

| 

Type

 | 

Value

 | 

Payload

 |
| --- | --- | --- |
| 

Data

 | 

0

 | 

Pebble protocol bytes, up to the ATT MTU minus 4

 |
| 

Ack

 | 

1

 | 

None; acknowledges data up to and including the sequence number

 |
| 

Reset request

 | 

2

 | 

From the watch: its PPoGATT version and serial number

 |
| 

Reset complete

 | 

3

 | 

The sender’s receive and transmit windows

 |

The Pebble protocol stream is cut into data packets regardless of message boundaries.

### Handshake

```
sequenceDiagram
  participant W as Watch (client)
  participant P as Phone (PPoGATT server)
  Note over W,P: forward role, after service discovery
  W->>P: read Meta
  P-->>W: versions, app UUID, session type
  W->>P: subscribe to Data
  W->>P: Reset request (version, serial)
  P->>W: Reset complete (windows)
  Note over W: open the session
  W->>P: Reset complete (windows)
  Note over W,P: data flows both ways
```

In the reversed role the phone subscribes to the watch’s Data characteristic and sends the first reset request.

A reset, started by either side, starts the session over: the watch closes its session, dropping what was queued, and opens a new one once the reset completes. Either side may ask for one when it loses track of the sequence numbers.

### Data and acknowledgments

Each side sends up to a window of unacknowledged data packets. Each side announces the windows it wants in its reset complete, and each side uses the smaller of the two: the watch asks to send up to 31 packets, and to receive about 4500 bytes’ worth.

```
sequenceDiagram
  participant W as Watch
  participant P as Phone
  W->>P: Data sn=0
  W->>P: Data sn=1
  W->>P: Data sn=2
  P->>W: Ack sn=2
  Note over W: consume sn 0-2 from the send queue
  P->>W: Data sn=0
  P->>W: Data sn=1
  Note over W: coalesce acks, up to 200 ms or half the window
  W->>P: Ack sn=1
```

Receiving:

- A data packet with the expected sequence number goes to the session and is acknowledged; any other is dropped, and the phone sends it again.

- Acknowledgments are coalesced: one is sent when half the receive window is pending or after 200 ms.

Sending:

- An acknowledgment releases every packet up to its sequence number, and the watch consumes their bytes from the session’s send queue.

- A repeated acknowledgment of the last packet means the phone missed what followed; the watch lets the timeout resend it rather than resending at once.

- An acknowledgment out of range resets the session.

### Recovery

```
stateDiagram-v2
  direction LR
  Open --> Open: ack timeout,<br/>resend from the oldest<br/>unacknowledged packet
  Open --> Resetting: 2 timeouts in a row,<br/>or a bad ack
  Resetting --> Open: reset complete
  Resetting --> Resetting: no reset complete in time
  Resetting --> Disconnect: 5 resets in a row
  Disconnect --> Stalled: 2 disconnects in a row
  Stalled --> Open: the phone resets
```

- An acknowledgment is expected within 5 to 6 s. When it does not come, the watch sends again from the oldest unacknowledged packet.

- After 2 timeouts in a row, or a reset complete that does not come, the watch resets the session.

- After 5 resets in a row it disconnects the phone. After 2 such disconnects in a row it stops resetting and waits for the phone to reset, so a broken phone app cannot make the watch reconnect forever.

- When the BLE stack has no buffers left, the watch tries the write again 20 ms later, doubling the delay each time up to 200 ms.

## Console

The console transport carries the Pebble protocol in frames on the serial console’s channel `P`, between text lines (see [Console](https://developer.repebble.com/pebbleos/docs/subsystems/console.md)). It lets host tools talk to a watch over its debug port, alongside the phone: its sessions are hybrid and shared, and the phone’s system session stays the preferred one.

The first byte of a frame’s payload is an opcode:

| 

Opcode

 | 

Value

 | 

Rest of the payload

 |
| --- | --- | --- |
| 

Data

 | 

1

 | 

Pebble protocol bytes

 |
| 

Open

 | 

2

 | 

None

 |
| 

Close

 | 

3

 | 

None

 |

```
sequenceDiagram
  participant H as Host
  participant W as Watch
  H->>W: Open
  Note over W: open a hybrid session
  W->>H: Open
  H->>W: Data (Pebble protocol)
  W->>H: Data seq=n
  H->>W: ack seq=n
  Note over W: consume the frame's bytes,<br/>send the next one
  H->>W: Close
  W->>H: Close
```

Frames from the watch carry a sequence number and are sent one at a time: the watch sends a frame again every 200 ms until the host acknowledges it, and closes the session after 25 tries. A data frame for a session the watch does not have, after a restart for instance, gets a close back.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/subsystems/pp/transports.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/subsystems/pp/transports.md).


---


---

# USB

Source: https://developer.repebble.com/pebbleos/docs/subsystems/usb/

`subsys/usb/` is the device side of USB: the board is a USB device, a host enumerates it. Its public API is `include/pbl/usb/usbd.h`. It is built with `CONFIG_USB_DEVICE`, on the board’s USB device controller, its `udc` role.

```
flowchart TD
  fn["Functions<br/>CDC ACM, DFU, ..."]
  usbd["Device stack<br/>subsys/usb/usbd.c"]
  udc["USB device controller<br/>pbl/drivers/udc.h"]
  drv["Controller driver<br/>MUSB, ..."]
  fn -- "descriptors, class requests, transfers" --> usbd
  usbd -- "endpoints, transfers" --> udc
  udc --> drv
```

## The device

The device has one configuration, made of the functions defined with `PBL_USBD_FUNCTION_DEFINE()`, in the order of their names. Each gives its interface and endpoint descriptors, numbered on its own (see [Interface and endpoint numbers](#usb-numbers)). The stack answers the standard requests on endpoint 0, builds the configuration descriptor from the functions, setting the maximum packet size of bulk endpoints and the interval of interrupt ones for the bus speed, and enables the endpoints when the host configures the device. On a high-speed controller it also gives the device qualifier and the other-speed configuration, the device and its configuration as they would be at the other speed. Class and vendor requests to an interface go to its function, and so do the ends of the transfers on its endpoints. All of it runs from the controller’s interrupt.

| 

Option

 | 

Default

 | 

Purpose

 |
| --- | --- | --- |
| 

`CONFIG_USB_DEVICE_VID`

 | 

`0x1209`

 | 

Vendor ID, pid.codes’

 |
| 

`CONFIG_USB_DEVICE_PID`

 | 

`0x0001`

 | 

Product ID, pid.codes’ test one

 |
| 

`CONFIG_USB_DEVICE_MANUFACTURER`

 | 

`PebbleOS`

 | 

Manufacturer string

 |
| 

`CONFIG_USB_DEVICE_PRODUCT`

 | 

`PebbleOS device`

 | 

Product string

 |
| 

`CONFIG_USB_DEVICE_SERIAL_NUMBER`

 | 

`y`

 | 

Serial number string, from the SoC’s unique ID

 |
| 

`CONFIG_USB_DEVICE_REMOTE_WAKEUP`

 | 

`n`

 | 

Advertise remote wakeup

 |

The serial number is the unique ID of the SoC, from `mcu_get_serial()` ([MCU information](https://developer.repebble.com/pebbleos/docs/drivers/mcu.md)), folded to 48 bits by XOR and written as 12 uppercase hexadecimal digits, so that a host tells devices apart and names each the same every time it connects: macOS names the serial port `/dev/cu.usbmodem<serial><n>` instead of after the USB port it is plugged in, which it does for a 12-character serial number but not for one of 16 or more, hence the folding. The option is there on SoCs with a unique ID (`CONFIG_SOC_HAS_UNIQUE_ID`); a part whose ID is not programmed, as an SF32LB5x that has not been through factory test, has no serial number.

### Descriptors

`include/pbl/usb/usb.h` describes the standard descriptors as packed structures, `struct pbl_usb_desc_iface`, `struct pbl_usb_desc_ep` and the others, with the field names of the specification. A function gives its descriptors as one constant structure of them, in the order they are sent, class-specific ones defined next to the function. Their 16-bit fields are little-endian, which `PBL_CPU_TO_LE16()` gives in a static initializer:

```
static const struct PBL\_PACKED {struct pbl\_usb\_desc\_iface iface;struct pbl\_usb\_desc\_ep out;struct pbl\_usb\_desc\_ep in;} s\_desc = {.iface = {.bLength = sizeof(struct pbl\_usb\_desc\_iface),.bDescriptorType = PBL\_USB\_DESC\_INTERFACE,.bInterfaceNumber = 0U,.bNumEndpoints = 2U,.bInterfaceClass = 0xffU,},.out = {.bLength = sizeof(struct pbl\_usb\_desc\_ep),.bDescriptorType = PBL\_USB\_DESC\_ENDPOINT,.bEndpointAddress = 0x01U,.bmAttributes = PBL\_UDC\_EP\_BULK,.wMaxPacketSize = PBL\_CPU\_TO\_LE16(64U),},.in = {.bLength = sizeof(struct pbl\_usb\_desc\_ep),.bDescriptorType = PBL\_USB\_DESC\_ENDPOINT,.bEndpointAddress = 0x81U,.bmAttributes = PBL\_UDC\_EP\_BULK,.wMaxPacketSize = PBL\_CPU\_TO\_LE16(64U),},};PBL\_USBD\_FUNCTION\_DEFINE(vendor) = {.desc = &s\_desc,.desc\_len = sizeof(s\_desc),};
```

The descriptors stay constant: the stack fixes up the copy it sends, as the interface numbers and endpoint addresses of the device and the packet size of bulk endpoints for the bus speed.

### Interface and endpoint numbers

A function numbers its interfaces from 0 and its endpoints from 1 in each direction, as if it were the only function of the device: a function with one bulk endpoint in each direction has `0x01` and `0x81`. When the device connects, the stack walks the functions in order and gives each the next interface numbers of the device and, for each of its endpoints, the first endpoint of the controller that is free in that direction. On a controller whose endpoint numbers each serve one direction (`PBL_UDC_CAP_EP_ONE_DIR`, as the MUSB), an endpoint number taken in one direction is not given in the other. The same endpoint in several alternate settings of an interface keeps one endpoint of the controller. When the functions need more endpoints than the controller has, more than 16 interfaces or more than 8 functions, `pbl_usbd_enable()` fails with `-ENOSPC` and the device does not connect.

The stack puts the numbers of the device in the configuration descriptor as it sends it: `bFirstInterface` of interface association descriptors, `bInterfaceNumber` of interface descriptors and `bEndpointAddress` of endpoint descriptors, and in the function subsets of the Microsoft OS 2.0 descriptor set. A class-specific descriptor that names interfaces is the function’s to patch, in its `desc_fixup(desc, first_iface)`, called on the copy of each descriptor the stack does not know, as the serial port does for its union and call management descriptors.

Everything the stack hands a function uses the function’s own numbers: the interface of `set_alt()`, the low byte of `wIndex` in `class_request()` and `control_out()`, and the endpoint of `xfer_done()`. To start a transfer, a function asks for the endpoint of the controller with `pbl_usbd_ep()`:

```
#define EP\_OUT 0x01UPBL\_USBD\_FUNCTION\_DECLARE(vendor);static void prv\_rx\_start(void) {(void)pbl\_udc\_ep\_queue(UDC, pbl\_usbd\_ep(PBL\_USBD\_FUNCTION(vendor), EP\_OUT), s\_buf,sizeof(s\_buf));}
```

`PBL_USBD_FUNCTION_DECLARE()` lets code refer to the function before `PBL_USBD_FUNCTION_DEFINE()`. The host reads the numbers of the device from the descriptors; tools that select an endpoint should look it up there rather than assume one.

### Strings

A function names its strings with indices of its own, from 1, in the `iInterface` field of its interface descriptors and the `iFunction` field of its interface association descriptor, and lists them in `strings`: index `n` is `strings[n - 1]`. The stack numbers the strings of the device, after the manufacturer, the product and the serial number when it is built in, in the order of the functions, and puts those numbers in the configuration descriptor as it sends it, so the descriptors stay constant and functions do not have to know about each other. Indices in class-specific descriptors are left as they are.

### Alternate settings

An interface can have alternate settings, each an interface descriptor with the same `bInterfaceNumber`, its own `bAlternateSetting` and the endpoint descriptors that follow it. Settings of an interface may use the same endpoint addresses, with other types or packet sizes. Configuring the device selects setting 0 of every interface and enables its endpoints. On `SET_INTERFACE`, the stack disables the endpoints of the current setting, which ends their transfers with `-ECONNABORTED`, enables those of the new one, and calls the function’s `set_alt(iface, alt)`, where the function starts its transfers on them. A setting the interface does not have is stalled, and so are both requests while the device is not configured. `GET_INTERFACE` answers with the current setting.

```
static const char \*const s\_strings[] = {"Loopback off", "Loopback"};PBL\_USBD\_FUNCTION\_DEFINE(loopback) = {.desc = &s\_desc, /\* iInterface 1 for setting 0, 2 for setting 1 \*/.desc\_len = sizeof(s\_desc),.strings = s\_strings,.num\_strings = PBL\_ARRAY\_SIZE(s\_strings),.set\_alt = prv\_set\_alt,.xfer\_done = prv\_xfer\_done,};
```

[USB: Loopback with alternate settings](https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/loopback.md) is a complete function.

## USB power

A host is only there when it powers the connector’s VBUS. A board that senses that power points its USB controller at the charger on VBUS, whose input it is:

```
&usbc {vbus-charger = \<&pmuc\>;};
```

The controller class listens to the charger and reports power coming and going to the stack, which connects to the bus, its pull-up on, only while power is present, and leaves it when power goes, ending the configuration as a reset does. Disconnected, the controller holds no clock and blocks no idle state. Without `vbus-charger`, power counts as always present: the device connects as soon as it is enabled.

## Bus state

Functions get the bus state through their optional `event` callback, and other code through a listener:

```
static void prv\_usb\_event(enum pbl\_usbd\_event evt) {if (evt == PBL\_USBD\_EVENT\_SUSPENDED) {/\* At most the suspend current until the bus resumes \*/}}PBL\_USBD\_LISTENER\_DEFINE(app) = {.event = prv\_usb\_event};
```

| 

Event

 | 

When

 |
| --- | --- |
| 

`PBL_USBD_EVENT_CONNECTED`

 | 

The device connected to the bus, USB power present

 |
| 

`PBL_USBD_EVENT_DISCONNECTED`

 | 

The device left the bus, USB power gone

 |
| 

`PBL_USBD_EVENT_RESET`

 | 

The host reset the bus, which also ends a suspend

 |
| 

`PBL_USBD_EVENT_SUSPENDED`

 | 

The host suspended the bus

 |
| 

`PBL_USBD_EVENT_RESUMED`

 | 

The bus is active again, resumed by the host or the device

 |

Like the rest of the stack, they run from the controller’s interrupt, or from the charger’s work queue with interrupts locked for USB power.

## Suspend and remote wakeup

A host suspends the bus by stopping all traffic, for the devices on it to draw the suspend current at most. The controller driver then releases what it holds to move packets, so the SoC can idle deeper, and takes it again when the host resumes or resets the bus.

With `CONFIG_USB_DEVICE_REMOTE_WAKEUP`, the configuration descriptor tells the host the device can wake it. Once the host allows it, with SET\_FEATURE(DEVICE\_REMOTE\_WAKEUP), `pbl_usbd_wakeup()` resumes the suspended bus, from a thread: the controller signals resume, then the stack reports the bus resumed. It returns `-EACCES` when the host did not allow it, and `-EALREADY` when the bus is not suspended.

## BOS, WinUSB and WebUSB

`CONFIG_USB_DEVICE_MS_OS_20` and `CONFIG_USB_DEVICE_WEBUSB` make the device USB 2.1 (`bcdUSB` 0x0210), with a BOS descriptor: a USB 2.0 extension without link power management, and the platform capability of each. The stack answers their vendor requests to the device itself.

A function that gives a device interface GUID in `winusb_guid` is bound to WinUSB on Windows hosts, without a driver package, and applications find it by that GUID:

```
PBL\_USBD\_FUNCTION\_DEFINE(vendor) = {....winusb\_guid = "{DE07B10A-24B5-440C-A638-F3855BEB7979}",};
```

With `CONFIG_USB_DEVICE_MS_OS_20`, the stack builds the Microsoft OS 2.0 descriptor set from those functions: the WINUSB compatible ID and a `DeviceInterfaceGUIDs` registry property for each. When the device has more than one interface, each of those functions goes in a function subset, from its first interface, within a subset of the configuration. The set is sent for vendor code 0x01, and the BOS platform capability leaves it out when no function gives a GUID.

`CONFIG_USB_DEVICE_WEBUSB` adds the WebUSB platform capability, vendor code 0x02. `CONFIG_USB_DEVICE_WEBUSB_LANDING_PAGE` is the URL browsers may offer to open when the device connects, sent for `GET_URL`; empty, the device has none. Browsers reach interfaces that no driver of the host has claimed, as a vendor interface bound to WinUSB.

`samples/subsys/usb/webusb` is a vendor interface that echoes what the host sends, with both.

## Serial ports

`CONFIG_USB_CDC_ACM` adds serial ports, CDC ACM, as UARTs: `USB_CDC_ACM_UART(n)` in `include/pbl/usb/cdc_acm.h`, for the `CONFIG_USB_CDC_ACM_COUNT` ports, 1 by default. The device connects to the bus when a port comes up. A board or an application can give a port a role, as the console’s:

```
console\_uart:symbol: USB\_CDC\_ACM\_UART(0)include: pbl/usb/cdc\_acm.h
```

`CONFIG_USB_CDC_ACM_NAME` (default `Serial port`) is the name the host shows for a port, its function and interface string. With several ports, port `n` is named after it, followed by `n`: `Serial port 0`, `Serial port 1`.

The ports are one function of the device. Port `n` is an interface association of the function’s interfaces `2n` and `2n+1`, with its endpoints `0x81 + 2n` (notifications), `0x01 + n` (OUT) and `0x82 + 2n` (IN); the stack numbers them, as it does for any function (see [Interface and endpoint numbers](#usb-numbers)), so the functions after the serial ports take the interfaces after theirs. On the MUSB of the SF32LB57, whose seven endpoints besides endpoint 0 each serve one direction, two ports take six of them; with more ports than the controller has endpoints for, `pbl_usbd_enable()` fails with `-ENOSPC`.

A port sends only while the host has it open: the device configured, and DTR held by the host, as a terminal does while it has the port open (`pbl_usb_cdc_acm_dtr()`). Until then, the port keeps what is written, an early console’s boot output included, in a buffer of `CONFIG_USB_CDC_ACM_TX_BUF_SIZE` bytes, 1024 by default, and sends it once the host opens the port. Bytes that do not fit in the buffer are dropped, whether the port is open or not: the UART’s writes run with interrupts locked, so they cannot wait for the controller to send.

The line coding the host sets is kept and read back as set; it does not change the port. Breaks the host sends are ignored.

Received bytes go to the UART’s receive callback, from the interrupt, without flow control: a callback that cannot keep up loses them.

## Firmware upgrade

`CONFIG_USB_DFU` adds a Device Firmware Upgrade 1.1 interface in DFU mode (`include/pbl/usb/dfu.h`): the host downloads an image to a flash partition and uploads it back, with a standard tool such as `dfu-util`. The function has one interface, numbered among the other functions’, and uses endpoint 0 only.

The partition is a region the application defines, by the label of a partition of the flash serving the `flash` role:

```
PBL\_USB\_DFU\_REGION\_DEFINE(image, PART\_DFU);
```

The region is alternate setting 0 of the interface; only one region is supported for now. A download starts at the beginning of the partition: each block is written once the subsectors it reaches are erased, and a block that would go past the end of the partition fails with `errADDRESS`, before anything is written. An upload reads the partition from its beginning and ends with a short block at its end.

The flash is not accessed from the controller’s interrupt. A downloaded block is erased and written by a work item on the system work queue, and the device answers `DFU_GETSTATUS` with `dfuDNBUSY` and a poll timeout from the flash’s subsector erase time until it is done. Upload blocks are read ahead by the same work item, into one of two buffers while the host reads the other. The device is manifestation tolerant: once a download ends it goes back to `dfuIDLE`, ready for another one.

| 

Option

 | 

Default

 | 

Purpose

 |
| --- | --- | --- |
| 

`CONFIG_USB_DFU_TRANSFER_SIZE`

 | 

`2048`

 | 

Largest block, `wTransferSize`; the function keeps three

 |

### Flashing with dfu-util

With the device connected, `dfu-util` lists its interface, downloads an image and uploads it back (`brew install dfu-util` on macOS, the `dfu-util` package on Linux distributions):

```
dfu-util -l
dfu-util -d 1209:0001 -a 0 -D image.bin
dfu-util -d 1209:0001 -a 0 -U readback.bin -Z $(stat -f %z image.bin)cmp image.bin readback.bin
```

`-Z` stops the upload at the size of the image; without it the whole partition is read. On Linux, `stat -c %s` gives the size.

## Test function

`CONFIG_USB_TEST` adds a vendor-class function for testing the stack and the controller from a host, which the integration tests in `tests/integration/usb` drive (see [Integration tests](https://developer.repebble.com/pebbleos/docs/development/tests/integration.md)), with the `samples/subsys/usb/test` sample. It has one interface and five endpoints, whose own addresses below are also those of the device when it is the only function on a controller whose endpoint numbers each serve one direction:

| 

Endpoint

 | 

Type

 | 

What it does

 |
| --- | --- | --- |
| 

`0x01`, `0x82`

 | 

Bulk

 | 

Loopback: what arrives on `0x01` goes back on `0x82`, ending with a zero-length packet when it fills its packets

 |
| 

`0x03`

 | 

Bulk

 | 

Sink: checks that the bytes of each packet count up from its sequence number

 |
| 

`0x84`

 | 

Bulk

 | 

Source: sends packets whose bytes count up from their sequence number

 |
| 

`0x85`

 | 

Interrupt

 | 

A 16-byte packet every frame the host polls, its first four bytes its sequence number

 |

Its vendor requests, to its interface:

| 

Request

 | 

Direction

 | 

What it does

 |
| --- | --- | --- |
| 

`0x01`

 | 

OUT

 | 

Stores up to 1024 bytes; more stall

 |
| 

`0x02`

 | 

IN

 | 

Returns `wValue` bytes of what was stored

 |
| 

`0x03`

 | 

Either

 | 

Stalls

 |
| 

`0x04`

 | 

OUT

 | 

Clears the counters and the sink’s sequence number

 |
| 

`0x05`

 | 

IN

 | 

Returns the counters, five 32-bit little-endian words: loopback, source and sink bytes, sink errors, interrupt packets

 |

## Controllers

A controller driver implements `struct pbl_udc_ops` and reports bus events, setup packets, suspend and resume among them, and the end of transfers from its interrupt. Its optional `wakeup` op signals resume to the host, which the MUSB and DWC2 drivers implement.

Drivers may move transfers by DMA, so the buffers given to `pbl_udc_ep_queue()` are aligned to `PBL_UDC_BUF_ALIGN`, a data cache line, in memory the controller reaches. OUT ones, but for endpoint 0, take whole packets and share no cache line with other data.

| 

Driver

 | 

Controllers

 |
| --- | --- |
| 

`drivers/udc/musb.c`

 | 

Mentor Graphics MUSB, as the full-speed USB controller of the SF32LB57, with its internal PHY; each endpoint number serves one direction at a time (`PBL_UDC_CAP_EP_ONE_DIR`), with a FIFO its packet size rounded up to a power of two, given out as endpoints are enabled from the FIFO RAM the devicetree gives (`sifli,fifo-size`); a bulk OUT endpoint gets room for two packets while 128 bytes are left for the endpoints after it, so the host can send the next packet while the CPU reads one

 |
| 

`drivers/udc/dwc2.c`

 | 

Synopsys DesignWare USB 2.0 OTG, as the USB OTG HS of the STM32H7, at high speed with an external ULPI PHY; by DMA, multi-packet, when the core has it, through its FIFOs otherwise

 |

On the SF32LB57, the controller is clocked only while connected. While the bus is active, deep WFI keeps clk\_hpsys, its bus clocks undivided and the DLLs running for it, and deep sleep is blocked: with the bus clocks divided down, the controller sometimes misses the host suspending the bus. While the host suspends the bus, deep WFI drops them, the controller seeing the host resume or reset the bus on HRC48 too; deep sleep, which stops the controller, stays blocked. The PMU’s charger senses USB power on the VBUS input of the package, and its interrupt wakes HPSYS from deep sleep.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/subsystems/usb.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/subsystems/usb.md).


---


---

# Wire protocol

Source: https://developer.repebble.com/pebbleos/docs/subsystems/pp/protocol/

This page describes the Pebble protocol messages, independently of the link that carries them. The definitions are in `include/pbl/pp/protocol.h`.

## Messages

A message is a 4-byte header followed by its payload. Header fields are big endian:

| 

Offset

 | 

Size

 | 

Field

 |
| --- | --- | --- |
| 

0

 | 

2

 | 

Payload length

 |
| 

2

 | 

2

 | 

Endpoint ID

 |
| 

4

 | 

length

 | 

Payload

 |

| 

Limit

 | 

Value

 | 

 |
| --- | --- | --- |
| 

`PBL_PP_MAX_INBOUND_PAYLOAD_PRIVATE`

 | 

2044 bytes

 | 

From the Pebble mobile app

 |
| 

`PBL_PP_MAX_INBOUND_PAYLOAD_PUBLIC`

 | 

144 bytes

 | 

What apps without PebbleKit JS are told to expect

 |
| 

`PBL_PP_MAX_OUTBOUND_PAYLOAD`

 | 

656 bytes

 | 

To the phone

 |

Messages follow each other with nothing in between: the stream carries no other framing, and a link may split it anywhere. Payloads are in each endpoint’s own format, most of them little endian.

## Endpoints

| 

ID

 | 

Name

 | 

In PRF

 | 

Defined in

 |
| --- | --- | --- | --- |
| 

`0x0000`

 | 

Meta

 | 

yes

 | 

`subsys/pp/meta.c`

 |
| 

`0x000b`

 | 

Clock (time)

 | 

 | 

`pebble/services/clock/service.c`

 |
| 

`0x0010`

 | 

System version

 | 

yes

 | 

`pebble/kernel/system_versions.c`

 |
| 

`0x0011`

 | 

Remote version

 | 

yes

 | 

`subsys/pp/version.c`

 |
| 

`0x0012`

 | 

System message

 | 

yes

 | 

`pebble/kernel/system_message.c`

 |
| 

`0x0020`

 | 

Music

 | 

 | 

`pebble/services/music/endpoint.c`

 |
| 

`0x0021`

 | 

Phone

 | 

 | 

`pebble/services/phone_pp/service.c`

 |
| 

`0x0030`

 | 

AppMessage

 | 

 | 

`pebble/services/app_message/app_message_receiver.c`

 |
| 

`0x0031`

 | 

Launcher AppMessage

 | 

 | 

`pebble/process_management/launcher_app_message.c`

 |
| 

`0x0032`

 | 

App customization

 | 

 | 

`pebble/process_management/app_custom_icon.c`

 |
| 

`0x0033`

 | 

BLE control

 | 

yes

 | 

`pebble/services/bluetooth/pp_ble_control.c`

 |
| 

`0x0034`

 | 

App run state

 | 

 | 

`pebble/process_management/app_run_state.c`

 |
| 

`0x0035`

 | 

Imaging

 | 

 | 

`pebble/services/imaging/imaging.c`

 |
| 

`0x038f`

 | 

Health sync

 | 

 | 

`pebble/services/health_sync_endpoint/service.c`

 |
| 

`0x07d1`

 | 

Ping

 | 

 | 

`pebble/services/ping/service.c`

 |
| 

`0x07d2`

 | 

Log dump

 | 

yes

 | 

`pebble/services/log_dump_endpoint/service.c`

 |
| 

`0x07d3`

 | 

Reset

 | 

yes

 | 

`pebble/kernel/util/fw_reset.c`

 |
| 

`0x07d6`

 | 

App log

 | 

 | 

`pebble/services/app_log_endpoint/service.c`

 |
| 

`0x1389`

 | 

Factory registry

 | 

yes

 | 

`pebble/services/registry_endpoint/service.c`

 |
| 

`0x1771`

 | 

App fetch

 | 

 | 

`pebble/services/app_fetch_endpoint/service.c`

 |
| 

`0x1a7a`

 | 

Data logging

 | 

 | 

`pebble/services/data_logging/dls_endpoint.c`

 |
| 

`0x1f40`

 | 

Screenshot

 | 

 | 

`pebble/services/compositor/screenshot_pp.c`

 |
| 

`0x2328`

 | 

Get Bytes

 | 

yes

 | 

`pebble/services/get_bytes/get_bytes.c`

 |
| 

`0x2710`

 | 

Audio

 | 

 | 

`pebble/services/audio_endpoint/service.c`

 |
| 

`0x2af8`

 | 

Voice

 | 

 | 

`pebble/services/voice_endpoint/service.c`

 |
| 

`0x2cb0`

 | 

Timeline action

 | 

 | 

`pebble/services/timeline/actions_endpoint.c`

 |
| 

`0xabcd`

 | 

App order

 | 

 | 

`pebble/services/app_order_endpoint/service.c`

 |
| 

`0xb1db`

 | 

BlobDB

 | 

 | 

`pebble/services/blob_db/endpoint.c`

 |
| 

`0xb2db`

 | 

BlobDB v2

 | 

 | 

`pebble/services/blob_db/endpoint2.c`

 |
| 

`0xbeef`

 | 

Put Bytes

 | 

yes

 | 

`pebble/services/put_bytes/put_bytes.c`

 |
| 

`0xcafe`

 | 

Poll remote

 | 

 | 

`pebble/services/poll_remote/service.c`

 |
| 

`0xcaff`

 | 

xsbug

 | 

 | 

`pebble/applib/moddable/moddable.c`, with moddable

 |
| 

`0xf00d`

 | 

Remote input

 | 

yes

 | 

`pebble/kernel/remote_input.c`

 |

The watch sends on any endpoint, including ones it does not receive on.

## Meta endpoint

The watch answers a message it cannot take on the meta endpoint, and drops its payload:

| 

Offset

 | 

Size

 | 

Field

 |
| --- | --- | --- |
| 

0

 | 

1

 | 

Error

 |
| 

1

 | 

2

 | 

Endpoint ID of the message, big endian

 |

| 

Error

 | 

Value

 | 

Meaning

 |
| --- | --- | --- |
| 

Unhandled

 | 

`0xdc`

 | 

No such endpoint in this firmware

 |
| 

Corrupted

 | 

`0xd0`

 | 

A malformed message; the response is the error byte alone

 |

Messages the watch accepts but has no room for, such as a large message while the kernel heap is short, are dropped without a response.

## Version and capabilities

As soon as a session opens, the watch asks the phone for its version on the remote version endpoint, `0x0011`. The phone’s answer sets the session’s capabilities, which code checks before using features the phone may lack. A transport that knows its peer up front, the console, sets capabilities when it opens the session, and the answer replaces them.

```
sequenceDiagram
  participant W as Watch
  participant P as Phone
  Note over W: session opens
  W->>P: 0x0011 [0x00] version request
  P->>W: 0x0011 [0x01, response]
  Note over W: set capabilities,<br/>PBL_PP_SESSION_CAPABILITIES,<br/>PEBBLE_REMOTE_APP_INFO_EVENT (system only)
```

The phone asks for the watch’s versions the same way, on the system version endpoint, `0x0010`.

The response comes in three versions, told apart by their length. Each extends the previous one:

| 

Field

 | 

Size

 | 

Since

 | 

 |
| --- | --- | --- | --- |
| 

Library version

 | 

4

 | 

v1

 | 

Deprecated

 |
| 

Session capabilities

 | 

4

 | 

v1

 | 

Deprecated

 |
| 

Platform

 | 

4

 | 

v1

 | 

Big endian; bits 0-2 are the phone OS

 |
| 

Response version

 | 

1

 | 

v2

 | 

2

 |
| 

Major, minor, bugfix

 | 

3

 | 

v2

 | 

Version of the mobile app

 |
| 

Protocol capabilities

 | 

4

 | 

v3

 | 

Little endian bit field, see below

 |

The 1.x Android app repeats its response, so a v1 response may be as long as a v2 one; it then has no capabilities. A response shorter than v1 is ignored.

The phone OS, `enum pbl_pp_remote_os`, is unknown (0), iOS (1), Android (2), macOS (3), Linux (4) or Windows (5). It reaches the rest of the firmware in `PEBBLE_REMOTE_APP_INFO_EVENT`.

### Capabilities

`enum pbl_pp_capability` names the bits the firmware checks; `struct pbl_pp_capabilities` lays out all of them as the phone sends them.

| 

Bit

 | 

Capability

 | 

Phone supports

 |
| --- | --- | --- |
| 

0

 | 

`PBL_PP_CAP_RUN_STATE`

 | 

The app run state endpoint

 |
| 

1

 | 

`PBL_PP_CAP_INFINITE_LOG_DUMPING`

 | 

Log dumps of any length

 |
| 

2

 | 

`PBL_PP_CAP_EXTENDED_MUSIC`

 | 

The extended music service

 |
| 

3

 | 

`PBL_PP_CAP_EXTENDED_NOTIFICATIONS`

 | 

The extended notification service

 |
| 

4

 | 

`PBL_PP_CAP_LANGUAGE_PACK`

 | 

Language pack installation

 |
| 

5

 | 

`PBL_PP_CAP_APP_MESSAGE_8K`

 | 

8 KiB AppMessage buffers

 |
| 

6

 | 

`PBL_PP_CAP_ACTIVITY_INSIGHTS`

 | 

Activity insights

 |
| 

7

 | 

`PBL_PP_CAP_VOICE_API`

 | 

The voice API

 |
| 

8

 | 

`PBL_PP_CAP_SEND_TEXT`

 | 

Sending text

 |
| 

9

 | 

`PBL_PP_CAP_NOTIFICATION_FILTERING`

 | 

Notification filtering

 |
| 

10

 | 

`PBL_PP_CAP_UNREAD_COREDUMP`

 | 

Fetching unread core dumps

 |
| 

11

 | 

`PBL_PP_CAP_WEATHER_APP`

 | 

The weather app

 |
| 

12

 | 

`PBL_PP_CAP_REMINDERS_APP`

 | 

The reminders app

 |
| 

13

 | 

`PBL_PP_CAP_WORKOUT_APP`

 | 

The workout app

 |
| 

14

 | 

`PBL_PP_CAP_SMOOTH_FW_INSTALL_PROGRESS`

 | 

Smooth firmware install progress

 |
| 

17

 | 

`PBL_PP_CAP_IMAGING`

 | 

Serving images on the imaging endpoint

 |
| 

23

 | 

`PBL_PP_CAP_SETTINGS_SYNC`

 | 

Syncing settings through BlobDB

 |
| 

26

 | 

`PBL_PP_CAP_NOTIFICATION_WINDOW_STATE`

 | 

Tracking which notification the watch shows

 |

The Bluetooth service caches the system session’s capabilities, so that code can check them while the phone is away. The `app_session` service caches the capabilities of each app’s phone counterpart in the same way.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/subsystems/pp/protocol.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/subsystems/pp/protocol.md).


---


---

# Benchmark: Kernel

Source: https://developer.repebble.com/pebbleos/docs/samples/benchmarks/kernel/

This sample times the kernel’s basic operations with the CPU cycle counter, a thousand times each: uncontended semaphore, mutex and queue operations, an allocation, switching to another thread and back, creating a thread, and getting work to run on a queue.

On the native build a cycle is a nanosecond of the host’s clock and only says the sample runs; the ones worth comparing between commits come from a watch. `empty measurement` is the cost of reading the counter, included in every other line. The emulator’s cycle counter does not count, so the sample is not run there.

Run:

`pbl samples samples/benchmarks/kernel`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<inttypes.h\>#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/malloc.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/kernel/mutex.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/thread.h\>#include \<pbl/kernel/time.h\>#include \<pbl/kernel/work.h\>#define ITERATIONS 1000U/\* Runs body ITERATIONS times and reports the average and the best time of one. \*/#define BENCH(name, body) \ do { \ uint32\_t \_total = 0; \ uint32\_t \_best = UINT32\_MAX; \ for (unsigned int \_i = 0; \_i \< ITERATIONS; \_i++) { \ uint32\_t \_start = pbl\_cycle\_get\_32(); \ body; \ uint32\_t \_cycles = pbl\_cycle\_get\_32() - \_start; \ \_total += \_cycles; \ \_best = \_cycles \< \_best ? \_cycles : \_best; \ } \ prv\_report(name, \_total / ITERATIONS, \_best); \ } while (0)static PBL\_SEM\_DEFINE(s\_sem, 0, 1);static PBL\_MUTEX\_DEFINE(s\_mutex);static PBL\_MSGQ\_DEFINE(s\_msgq, sizeof(uint32\_t), 4);/\* For the switches to a thread of higher priority and back. \*/static PBL\_SEM\_DEFINE(s\_ping, 0, 1);static volatile uint32\_t s\_work\_started;PBL\_THREAD\_STACK\_DEFINE(s\_peer\_stack, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_waiter\_stack, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_short\_stack, 1024);static struct pbl\_thread s\_peer;static struct pbl\_thread s\_waiter;static struct pbl\_thread s\_short;static void prv\_report(const char \*name, uint32\_t average, uint32\_t best) {uint32\_t ns = (uint32\_t)((uint64\_t)average \* 1000000000U / pbl\_cycles\_per\_sec());/\* No padding: hashed logs take plain conversions only. \*/printf("bench: %s: avg %" PRIu32 " cycles (%" PRIu32 " ns), best %" PRIu32 " cycles\n", name,average, ns, best);}static void prv\_peer(void \*arg) {for (;;) {pbl\_thread\_yield();}}static void prv\_waiter(void \*arg) {for (;;) {pbl\_sem\_take(&s\_ping, PBL\_FOREVER);}}static void prv\_short(void \*arg) {}static void prv\_work(struct pbl\_work \*work) {s\_work\_started = pbl\_cycle\_get\_32();}static PBL\_WORK\_DEFINE(s\_work, prv\_work);static void prv\_start(struct pbl\_thread \*t, const char \*name, pbl\_thread\_entry\_t entry,pbl\_prio\_t prio, void \*stack, size\_t stack\_size) {const struct pbl\_thread\_attr attr = {.name = name,.entry = entry,.prio = prio,.privileged = true,.stack = stack,.stack\_size = stack\_size,};pbl\_thread\_create(t, &attr);}int main(void) {uint32\_t msg = 0;uint32\_t start;start = pbl\_cycle\_get\_32();pbl\_sleep\_ms(10);if (pbl\_cycle\_get\_32() == start) {fprintf(stderr, "bench: the cycle counter does not count on this board\n");return -ENOTSUP;}printf("bench: %u iterations each, %" PRIu32 " cycles per second\n", ITERATIONS,pbl\_cycles\_per\_sec());BENCH("empty measurement", {});BENCH("sem give + take", {pbl\_sem\_give(&s\_sem);pbl\_sem\_take(&s\_sem, PBL\_NO\_WAIT);});BENCH("mutex lock + unlock", {pbl\_mutex\_lock(&s\_mutex, PBL\_NO\_WAIT);pbl\_mutex\_unlock(&s\_mutex);});BENCH("msgq put + get", {pbl\_msgq\_put(&s\_msgq, &msg, PBL\_NO\_WAIT);pbl\_msgq\_get(&s\_msgq, &msg, PBL\_NO\_WAIT);});BENCH("malloc + free, 64 bytes", { pbl\_free(pbl\_malloc(64)); });/\* A thread of main's priority that only yields: each yield here is two switches. \*/prv\_start(&s\_peer, "peer", prv\_peer, CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO, s\_peer\_stack,sizeof(s\_peer\_stack));BENCH("yield, there and back", { pbl\_thread\_yield(); });pbl\_thread\_abort(&s\_peer);/\* A waiter above main: the give switches to it, and it blocks again at once. \*/prv\_start(&s\_waiter, "waiter", prv\_waiter, CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO + 1, s\_waiter\_stack,sizeof(s\_waiter\_stack));BENCH("sem wake, there and back", { pbl\_sem\_give(&s\_ping); });pbl\_thread\_abort(&s\_waiter);BENCH("thread create, run, end", {prv\_start(&s\_short, "short", prv\_short, CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO + 1, s\_short\_stack,sizeof(s\_short\_stack));});/\* The high priority queue runs above main, so its work starts before submit returns. \*/{uint32\_t total = 0;uint32\_t best = UINT32\_MAX;for (unsigned int i = 0; i \< ITERATIONS; i++) {uint32\_t submitted = pbl\_cycle\_get\_32();pbl\_work\_submit(&pbl\_sys\_workq\_high, &s\_work);uint32\_t cycles = s\_work\_started - submitted;total += cycles;best = cycles \< best ? cycles : best;}prv\_report("work submit to start", total / ITERATIONS, best);}printf("Sample done\n");return 0;}
```

## Output

```
bench: 1000 iterations each, \d+ cycles per second
bench: empty measurement: avg \d+ cycles \(\d+ ns\), best \d+ cycles
bench: sem give \+ take: avg \d+ cycles \(\d+ ns\), best \d+ cycles
bench: mutex lock \+ unlock: avg \d+ cycles \(\d+ ns\), best \d+ cycles
bench: msgq put \+ get: avg \d+ cycles \(\d+ ns\), best \d+ cycles
bench: malloc \+ free, 64 bytes: avg \d+ cycles \(\d+ ns\), best \d+ cycles
bench: yield, there and back: avg \d+ cycles \(\d+ ns\), best \d+ cycles
bench: sem wake, there and back: avg \d+ cycles \(\d+ ns\), best \d+ cycles
bench: thread create, run, end: avg \d+ cycles \(\d+ ns\), best \d+ cycles
bench: work submit to start: avg \d+ cycles \(\d+ ns\), best \d+ cycles
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/benchmarks/kernel.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/benchmarks/kernel.md).


---


---

# Devicetree

Source: https://developer.repebble.com/pebbleos/docs/development/build_system/devicetree/

A board’s hardware is described by a devicetree: what is on it, where, and how it is wired. The tree follows the Linux devicetree bindings and conventions, so the same description could boot Linux on that SoC. It only exists at build time: nothing of it is stored or parsed by the firmware. Each device it describes becomes a static, read-only instance, as if it had been written by hand.

The devicetree decides two things:

- **Which drivers are built.** A driver is enabled by default when the tree has an enabled node it binds to, through a `DT_HAS_<compatible>_ENABLED` symbol in Kconfig.

- **Which devices exist, and how they are connected.** Each enabled node whose driver is enabled becomes a call to that driver’s instance macro.

The native boards, such as `native_emery`, run on the host and have no hardware to describe: their drivers define their devices in C, and their roles name them; see [Roles](#devicetree-roles). The QEMU boards run on emulated hardware, which a tree describes like any other: `dts/qemu/pebble.dtsi` for the machine, a board tree for each.

## Trees

| 

File

 | 

Contents

 |
| --- | --- |
| 

`dts/<vendor>/<soc>.dtsi`

 | 

The SoC, as `dts/sifli/sf32lb52.dtsi`: CPU, interrupt controller, peripherals, mostly `status = "disabled"`

 |
| 

`dts/qemu/pebble.dtsi`

 | 

The QEMU Pebble machines, whose peripherals are QEMU devices (`qemu,pebble-*`)

 |
| 

`boards/<board>/<board>.dtsi`

 | 

What the revisions of a board share

 |
| 

`boards/<board>/<board>-pinctrl.dtsi`

 | 

The pin control states of the board, on SoCs with a pin controller

 |
| 

`boards/<board>/<board>_<revision>.dts`

 | 

A revision, e.g. `obelix_pvt.dts`, or `<board>.dts` for boards with one

 |
| 

`boards/<board>/<board>_<core>.dts`

 | 

A core of a board with several, e.g. `stm32h747i_disco_m4.dts`, or `<board>_<revision>_<core>.dts` for one of a revision; a board variant of a core may have `<board>_<core>_<variant>.dts`, and one of a board without cores `<board>_<variant>.dts`

 |
| 

`include/dt-bindings/`

 | 

Constants the trees use, such as clock IDs and GPIO flags

 |
| 

`dts/bindings/`

 | 

Bindings that upstream does not have

 |
| 

`third_party/devicetree/patches/`

 | 

Patches to the upstream bindings, for what they lack

 |

A board tree includes its SoC tree, enables the peripherals it uses, and adds what is on the board: sensors on a bus, the flash on its controller, the panel, supplies switched by GPIOs.

```
&i2c2 {pinctrl-0 = \<&i2c2\_default\>;pinctrl-names = "default";clock-frequency = \<400000\>;dmas = \<&dmac1 5 23 2\>;dma-names = "rx";status = "okay";lsm6dso: imu@6a {compatible = "st,lsm6dso";reg = \<0x6a\>;interrupt-parent = \<&gpio1\>;interrupts = \<38 IRQ\_TYPE\_EDGE\_RISING\>;mount-matrix = "-1", "0", "0","0", "1", "0","0", "0", "1";};};
```

## From tree to instances

```
flowchart TD
  dts["boards/&lt;board&gt;/*.dts<br/>dts/*/*.dtsi<br/>add-on and application overlays"]
  dtc["dtmap.py: C preprocessor, dtc"]
  dtb["board.dtb"]
  kdt["Kconfig.dt<br/>DT_HAS_*_ENABLED"]
  kconfig["Kconfig"]
  cfg[".config"]
  dtmap["dtmap.py"]
  specs["*.dtmap.yaml, *.class.yaml, *.regs.yaml"]
  roles["roles.yml"]
  out["devicetree/devices.h<br/>devicetree/partitions.h<br/>devicetree/idle_states.h<br/>devicetree/regs.h<br/>devicetree/instances/*.inc<br/>devicetree/roles.c"]
  drv["drivers"]
  dts --> dtc --> dtb --> kdt --> kconfig --> cfg --> dtmap
  dtb --> dtmap
  specs --> dtmap --> out --> drv
  roles --> dtmap

  classDef app fill:#fa4a36,stroke:#fa4a36,color:#ffffff
  classDef system fill:#fd8a7c,stroke:#fd8a7c,color:#171717
  classDef base fill:#525252,stroke:#525252,color:#ffffff
  class dts,roles,out app
  class dtc,kconfig,dtmap system
  class dtb,kdt,cfg,specs,drv base
```

1. **Compile.** When the build directory is configured, `tools/cmake/kconfig.py` has `tools/devicetree/dtmap.py` compile the board’s tree before Kconfig runs, followed by the overlays of its add-ons and of the application, if any; see [Add-ons](#devicetree-addons) and [Overlays](#devicetree-overlays). The C preprocessor runs first, with `boards/`, `dts/` and `include/` on the include path, then `dtc`, into `devicetree/board.dtb` in the build. `dtc`’s default checks apply, with `unique_unit_address_if_enabled` in place of `unique_unit_address`; a warning fails the build.

2. **Kconfig.** In the same step, `dtmap.py` writes `devicetree/Kconfig.dt`, with one `DT_HAS_<compatible>_ENABLED` symbol for every compatible a driver binds to or a `compatible` argument names, set when the tree has an enabled node of that compatible. The root `Kconfig` sources it, and drivers default to it.

3. **Generate.** At build time, `dtmap.py` reads the compiled tree, the resolved `.config` and the specs of the drivers, and writes, under `generated/include/devicetree/`:

`dtc` is needed to configure a board with a tree; see [Getting started guide](https://developer.repebble.com/pebbleos/docs/getting_started.md).

## Writing trees

The trees follow Linux, so that what is learned there applies here and the other way around:

- **Bindings.** A node follows the upstream binding of its compatible when there is one, property for property. A binding of our own goes in `dts/bindings/`, written the way upstream would accept it. Where an upstream binding lacks what the hardware has, a compatible or a property, patches to it in `third_party/devicetree/patches/` add it, one per change, as mails `git format-patch` writes, numbered and applied in the order of their names, e.g. `0001-dt-bindings-arm-cpus-Add-Cortex-M33.patch`. Each carries the message it was, or is to be, submitted with, and `patches.yaml` there classifies it: `temporary`, with its upstream status (`not-submitted`, `submitted`, `applied` or `merged`) and the link to its submission, or `permanent`, with the reason upstream will never take it.

- **Compatibles.** A compatible names the part, e.g. `jdi,lpm015m135a`, never a family or a board. A peripheral that a whole SoC series shares lists the part it is on first and the first part that had it last, as `"nordic,nrf52840-twim", "nordic,nrf52832-twim"`: the driver names the last one in its spec, so one driver serves the series.

- **Hardware only.** A node is a piece of hardware: one node per hardware block, with generic node names (`i2c@`, `serial@`, `spi@`, `pwm@`, `display-controller@`). Software constructs, configuration and policy are not nodes.

- **Functions of a block.** A block that works as one of several peripherals, all through the same registers, has a node per function, siblings at the block’s address, each with its own compatible and label. Only one of them may be enabled, which `dtc` checks. A function that a block offers on top of its own, as a timer driving a PWM output, is a child node of the block:

- **Abstract IDs.** When a specifier identifies something inside the device it points to, such as one of the clocks of a clock controller, one of its resets or a request line of a DMA controller, the number is an ID that the binding defines in a header under `include/dt-bindings/`, never a register bit or the index a driver happens to use. The tree then only depends on the binding, as upstream requires, and a driver can number things as it likes: the `ids` key of its spec maps each ID to the driver’s number when the instances are generated, and an ID the driver does not know fails the build.

- **Pins.** On SoCs with a pin controller, pins are pin control states, with the generic pin configuration properties (`input-enable`, `bias-pull-up`, `drive-strength`, `output-low`). A group names its pins as its binding does: `pins` and `function` strings, or `pinmux` cells packing pin and function. Peripherals that select their own pins, as on the nRF52, take them as GPIO properties named after the signal (`scl-gpios`, `sck-gpios`, `tx-gpios`).

- **References.** A device that uses another one points to it, with the standard property for what it uses; see [References between devices](#devicetree-references).

### References between devices

Most of what a node describes is how it is wired to other devices: the regulator that powers it, the clock it runs from, the GPIO that enables it, the PWM that drives one of its inputs. The node of the device that uses something (the consumer) points to the node of the device that provides it (the provider), with a phandle and, when the provider has several of them, cells saying which one:

```
sensor@48 {compatible = "vendor,sensor";reg = \<0x48\>;vdd-supply = \<&ldo1\>;/\* a regulator \*/enable-gpios = \<&gpio0 5 GPIO\_ACTIVE\_HIGH\>; /\* pin 5 of a GPIO controller \*/interrupt-parent = \<&gpio0\>;interrupts = \<6 IRQ\_TYPE\_EDGE\_RISING\>;/\* an interrupt, here from a pin \*/clocks = \<&rcc RCC\_CLK\_SENSOR\>;/\* one of the clocks of the RCC \*/pwms = \<&timer1\_pwm 0 16666666 0\>;/\* a PWM channel, period, flags \*/};
```

The properties are the standard ones of the upstream bindings: `<name>-supply` for regulators, `<name>-gpios`, `interrupts` or `interrupts-extended`, `clocks`, `resets`, `dmas`, `pwms` and `mboxes`, with `-names` properties to pick an entry by name. A rail switched by a GPIO is a `regulator-fixed` node, so that its consumers refer to it as to any other regulator. Devices along a data path, such as a display controller and its panel, are connected by a graph: a `port` in each node, with an `endpoint` pointing at the other.

The generator turns each reference into C in two steps. The consumer’s spec says which reference fills which argument of its instance macro (`supply: vdd`, `gpio: enable`, `pwm: 0`); see [Specs](#devicetree-specs). The provider’s class, or its spec, gives the C of a reference to one of its devices from the cells (`provides`); see [Classes](#devicetree-classes). A reference to a node that is disabled, or whose driver is not enabled, fails the build, and the provider is initialized before the consumer; see [Initialization order](#devicetree-init-order).

### Connectors

A connector is a set of pins that another board plugs into. Its node is a nexus: references to it give a pin or an interrupt of the connector, and the node maps them to those of the board, with `gpio-map` and `interrupt-map`, as in the devicetree specification. What plugs in then refers to the connector alone, whatever board it is on:

```
lcm: connector {compatible = "vendor,lcm-connector";#gpio-cells = \<2\>;/\* connector pin, flags: the pin selects the entry, the flags pass through \*/gpio-map-mask = \<0xffffffff 0x0\>;gpio-map-pass-thru = \<0x0 0xffffffff\>;gpio-map = \<0 0 &gpio1 43 0\>,/\* reset \*/\<1 0 &gpio1 7 0\>;/\* touch reset \*/#address-cells = \<0\>;#interrupt-cells = \<2\>;interrupt-map = \<2 IRQ\_TYPE\_EDGE\_FALLING &gpio1 6 IRQ\_TYPE\_EDGE\_FALLING\>;};touchscreen@38 {interrupt-parent = \<&lcm\>;interrupts = \<2 IRQ\_TYPE\_EDGE\_FALLING\>;reset-gpios = \<&lcm 1 GPIO\_ACTIVE\_LOW\>;};
```

Each reference is followed through the maps to the provider: the specifier, masked by `<name>-map-mask`, selects the entry, and the bits of `<name>-map-pass-thru` come from the specifier given. This holds for every kind of reference with `#<name>-cells`. An interrupt map has no `interrupt-map-pass-thru`, so it lists each flag it accepts, and the connector takes `#address-cells = <0>`. A specifier no entry maps fails the build.

The buses and controllers wired to the connector get a label of their own in the board’s tree, next to their usual one, as do the pin states they take, so that what plugs in can refer to them without knowing the board:

```
lcm\_i2c: &i2c1 {pinctrl-0 = \<&i2c1\_default\>;pinctrl-names = "default";};
```

### Roles

Which device code uses for a purpose is not in the tree: which UART is the console, which flash holds the filesystem, which sensor is the accelerometer. These are roles. Each class lists the roles of its devices, with the Kconfig symbol that needs them, if any:

```
class: audiotype: struct pbl\_audioinclude: pbl/drivers/audio.hroles:mic: MICspeaker: SPEAKER
```

A role is reached from C as its name in capitals, a pointer declared by the class header, as `SPEAKER`:

| 

Role

 | 

Class

 | 

Needed by

 |
| --- | --- | --- |
| 

`console_uart`

 | 

`uart`

 | 

 |
| 

`qemu_uart`

 | 

`uart`

 | 

 |
| 

`bt_hci_uart`

 | 

`uart`

 | 

`NIMBLE_HCI_UART`

 |
| 

`bt_controller`

 | 

`rproc`

 | 

`NIMBLE_HCI_SF32LB`

 |
| 

`display`

 | 

`display`

 | 

`DISPLAY`

 |
| 

`backlight`

 | 

`backlight`

 | 

`BACKLIGHT`

 |
| 

`status_led`

 | 

`led`

 | 

 |
| 

`flash`

 | 

`flash`

 | 

`FLASH`

 |
| 

`accel`

 | 

`accel`

 | 

`ACCEL`

 |
| 

`mag`

 | 

`mag`

 | 

`MAG`

 |
| 

`als`

 | 

`als`

 | 

`ALS`

 |
| 

`pressure`

 | 

`pressure`

 | 

`PRESSURE`

 |
| 

`touch`

 | 

`touch`

 | 

`TOUCH`

 |
| 

`vibe`

 | 

`vibe`

 | 

`VIBE`

 |
| 

`mic`

 | 

`audio`

 | 

`MIC`

 |
| 

`speaker`

 | 

`audio`

 | 

`SPEAKER`

 |
| 

`die_temp`

 | 

`temp`

 | 

`TEMP`

 |
| 

`rtc`

 | 

`rtc`

 | 

`RTC`

 |
| 

`battery`

 | 

`battery`

 | 

 |
| 

`charger`

 | 

`charger`

 | 

`CHARGER`

 |
| 

`can_bus`

 | 

`can`

 | 

 |

A board gives each role it has a device in `boards/<board>/roles.yml`, and a revision changes them in `roles.<revision>.yml`, then a core in `roles.<core>.yml`, a board variant in `roles.<variant>.yml` and a board variant of a core in `roles.<core>_<variant>.yml`. A device is the label of a node, or a symbol for a device defined in C, with the header declaring it:

```
console\_uart: uart2flash: flash0accel:symbol: SIM\_ACCELinclude: pbl/drivers/imu/sim.h
```

The add-ons of the board add theirs in their `roles.yml`; see [Add-ons](#devicetree-addons). An application changes them in its `roles.yml`, then in `boards/<board>.roles.yml`, then `boards/<board>_<core>.roles.yml`, `boards/<board>_<variant>.roles.yml` and `boards/<board>_<core>_<variant>.roles.yml`: a role there replaces the board’s, and `null` removes it. A class object of the node is taken, so a node implementing several classes, as a display with its backlight, can have several roles.

`dtmap.py` writes `devicetree/roles.c`, defining each role whose symbol is enabled:

```
const struct pbl\_accel \*const ACCEL = &dt\_lsm6dso;
```

An enabled symbol whose role has no device, or a device with no driver, fails the build. A role no symbol needs is left out when its device has no driver.

### Add-ons

An add-on is hardware plugged into a connector of the board: a display module, an expansion board on a header. It lives in `boards/addons/<addon>/`, and is plugged in when the build is configured:

```
pbl configure --board sf32lb57_dpi_hdk --addon <addon> samples/demos/logo
```

`--addon` can be repeated. A sample plugs in those of its `addons` list; see [Samples](https://developer.repebble.com/pebbleos/docs/samples.md). An add-on has:

- `addon.yml`, with the compatibles of the connectors it needs:

- `<addon>.overlay`, the overlay of its devices, which refers to the connector, and to the labels the board gives what is wired to it, only.

- `boards/<board>.overlay`, optionally: what depends on the board too, as how the add-on sits on it.

- `roles.yml`, optionally: the roles of its devices, applied after the board’s.

Its overlays apply after the board’s tree, and before the application’s. Each add-on has a page in [Board Add-ons](https://developer.repebble.com/pebbleos/docs/addons.md).

### Overlays

An application changes the board’s tree with overlays, applied after it and its add-ons in this order: `app.overlay`, for every board, then `boards/<board>.overlay`. An overlay changes nodes by their label, and can add new ones:

```
&lsm6dso {status = "disabled";};&i2c2 {status = "okay";};
```

They take the include path and preprocessor of the board’s tree. A board without a tree has nothing to overlay, which fails the build.

### Validating

`tools/devicetree/validate.py` checks our bindings and the board trees with dtschema, against the upstream bindings and ours. The upstream bindings and their headers come from the `third_party/devicetree/devicetree-rebasing` submodule, pinned to a release, with the patches of `third_party/devicetree/patches/` applied: a patch that no longer applies fails, to rebase, and so does one upstream took, to drop. dtschema is in `requirements.txt`:

```
python3 tools/devicetree/validate.py \--bindings dts/bindings/<dir>/<vendor>,<part>.yaml \--all-trees
```

`--bindings` checks bindings as upstream checks its own: against the meta-schema, and their examples against the bindings. `--all-trees` compiles every board tree and checks it, then again with each add-on whose connectors it has; compiled trees, such as `build/devicetree/board.dtb`, can be given instead. CI checks the bindings a pull request adds or changes, and every tree.

## Connecting a driver

A driver takes part through three things: a class file for its class, a spec next to the driver, and the generated instances it includes. Classes and specs are found under `drivers/`, `kernel/` and `soc/`, and anywhere in the application’s directory, so an application can bring drivers of its own.

### Classes

A class is the software model of a kind of device, unknown to the tree and to the bindings. `<class>.class.yaml`, next to the class, gives its type, its header, and how other devices refer to one of its devices:

```
class: gpiotype: struct pbl\_gpio\_portinclude: pbl/drivers/gpio.hprovides:# Cells are \<pin flags\>gpio: "PBL\_GPIO(&{sym}, {0}, PBL\_GPIO\_DT\_FLAGS({1}))"absent:gpio: PBL\_GPIO\_NONE
```

A `provides` template turns a reference from another node into C: `{sym}` is the symbol of the referenced device, and `{0}`, `{1}`, … the cells of the specifier. Instance files include only class headers, so drivers do not need to know each other. `absent` gives, for a kind the class provides or for the class itself, the C of no reference: what an `optional` argument a node lacks stands for, and an entry with a 0 phandle in a list, as a chip select without a GPIO. It is `nullptr` for references that are pointers, as a regulator.

The objects of a class hold their `struct pbl_device` as `dev`. A class that differs says so with `device`: a template such as `"&{sym}"` for a class whose type is the device itself, or `false` for objects that are not devices, as pin states.

### Specs

`<driver>.dtmap.yaml`, next to the driver, says which compatible the driver binds to, which class it implements, and where each argument of its instance macro comes from:

```
compatible: vendor,soc-i2cconfig: I2C\_SOCclass: i2cdefine: PBL\_I2C\_SOC\_DEFINEargs:- name: true- reg: 0- irq: 0- clock: 0- prop: clock-frequencydefault: 100000- pinctrl: default
```

| 

Key

 | 

Meaning

 |
| --- | --- |
| 

`compatible`

 | 

The compatible the driver binds to. A node gets the drivers of the first compatible of its list that has an enabled one

 |
| 

`config`

 | 

The driver’s Kconfig symbol

 |
| 

`class`

 | 

The class it implements, or a list for a node giving several class objects

 |
| 

`define`

 | 

Its instance macro

 |
| 

`args`

 | 

The macro arguments after the symbol, in order

 |
| 

`symbol`

 | 

The symbol of each class object, when it is not `dt_<label>`: a template with `{sym}` for nodes with several class objects, or a fixed name for a device the driver still defines itself

 |
| 

`provides`

 | 

Templates of references to this driver’s devices, when they differ from the class’s

 |
| 

`header`

 | 

Driver headers the `provides` templates need, e.g. for the modes of the parts a panel driver supports

 |
| 

`ids`

 | 

How the abstract IDs of a binding map to the numbers of the driver; see below

 |
| 

`pinctrl`

 | 

For pin controllers: how pins and their configuration become C. `pin` formats each of `pins` with `{pin}` and `{function}`, `pinmux` each cell of `pinmux` with `{value}`; `flags` and `values` add the C of the configuration properties

 |
| 

`children`

 | 

For devices made of children, each an instance: those named in `names`, such as the regulators of a PMIC, or those with the property `property`, such as the ports of a pin controller, under the node or under its child `node`

 |
| 

`drives`

 | 

Compatibles of the child a node must have for the driver to bind to it, for a controller with a driver per kind of memory it can drive

 |
| 

`masters`

 | 

Compatibles of the controller in `dma-masters` a node must have for the driver to bind to it, for a DMA request router with a driver per kind of controller behind it

 |

Several drivers may bind to one compatible, each with its own spec, class and instance file `<compatible>_<class>.inc`, as the clock and the reset drivers of a clock controller that also resets. Drivers of the same class may share a compatible when their `masters` tell the nodes apart, each with the instance file `<compatible>_<class>_<master>.inc`. The instance file of a spec with several compatibles is named after the spec, e.g. `sharp_memory.inc` for `sharp_memory.dtmap.yaml`, or after its first compatible when it shares one.

An argument takes its value from one place:

| 

Kind

 | 

Value

 |
| --- | --- |
| 

`name: true`

 | 

The device name, from the label or the node name

 |
| 

`reg: <index or name>`

 | 

Address of a `reg` entry, translated through the `ranges` above

 |
| 

`size: <index or name>`

 | 

Size of a `reg` entry

 |
| 

`memory: <property>`

 | 

The RAM the region this phandle property points to is in, absent when it is no device; see [Reserved memory](#devicetree-reserved-memory)

 |
| 

`irq: <index or name>`

 | 

An interrupt, from `interrupts` or `interrupts-extended`

 |
| 

`clock`, `reset`, `mbox`, `hwlock`, `pwm`, `power-domain`

 | 

A specifier of `clocks`, `resets`, `mboxes`, `hwlocks`, `pwms`, `power-domains`, by index or by name; a `clock` name missing from `clock-names` is absent, for an input a node may lack

 |
| 

`assigned-clocks: <macro>`

 | 

The macro of each clock of `assigned-clocks`, with its parent from `assigned-clock-parents`, `{}` for none, and its rate in Hz from `assigned-clock-rates`, 0 for none

 |
| 

`dma: <name>`

 | 

A specifier of `dmas`, by name; absent when `dma-names` does not list it

 |
| 

`gpio: <name>`

 | 

`<name>-gpios`, or `gpios` for an empty name

 |
| 

`supply: <name>`

 | 

The regulator of `<name>-supply`

 |
| 

`pinctrl: <state>`

 | 

A pin control state, by name

 |
| 

`prop`, `string`, `strings`

 | 

A property, as a number, a string or a list of strings; with `item`, a `prop` is a table whose rows of `cells` cells are each formatted by `item`, as the OCV points of a battery

 |
| 

`flag: <property>`

 | 

`true` when a boolean property is present

 |
| 

`flags: {<property>: <C>}`

 | 

The C of each present boolean property, ORed

 |
| 

`parent: <kind>`

 | 

What the parent provides, as the bus of a device on it

 |
| 

`self: <kind>`

 | 

What a node provides, with `remote`, the device at the other end of a port

 |
| 

`phandle: <property>`

 | 

What the node this phandle property points to provides, as the battery of `monitored-battery`

 |
| 

`dma-window: true`

 | 

The one entry of the `dma-ranges` of the node’s bus that moves addresses, as `PBL_DMA_WINDOW(cpu, dma, size)`: a memory window a bus master reaches at another address than the CPU, absent without one

 |
| 

`consumers: <property>`

 | 

One more than the highest specifier cell, `index` (0 by default), that the enabled nodes give this one in that property, absent without any: how many channels of a mailbox are used, from `mboxes`

 |
| 

`list: [<compatible>, ...]`

 | 

One `item` per enabled child of the node reached through children of these compatibles, or of the node itself for `[]`: a template of the child’s `reg` cells and name, or a `define` with `args` read from the child, as the keys of `gpio-keys`

 |
| 

`id: true`

 | 

For `children`, the ID of the child

 |
| 

`compatible: true`

 | 

The C of the first of the node’s compatibles found in `values`, for a model named before the generic compatible the driver binds to, as the part of a flash

 |

with these options:

| 

Option

 | 

Meaning

 |
| --- | --- |
| 

`default`

 | 

Value when the node does not have it; without one, the build fails

 |
| 

`optional`

 | 

The `absent` value of the class of what the argument refers to when the node does not have it, so it may come anywhere: the class providing the kind, `regulator` for a `supply`, `ram` for a `memory`, or the `pinctrl` class of pin states. Without one, leave the argument out, for the trailing arguments of a variadic macro: a node that has an argument after an absent one fails the build. `list` arguments and `prop` tables are variadic too, so they come last

 |
| 

`variadic`

 | 

With `optional`, leave the argument out even when its class has an `absent` value, for a macro whose variadic tail means something by its presence, as a receive DMA channel that also gets a buffer

 |
| 

`index`

 | 

Which cell of a `prop`, or which entry of a `gpio` list

 |
| 

`cells`

 | 

The width of the rows of a `prop` table, 1 by default

 |
| 

`all`

 | 

Every entry of a `gpio` list

 |
| 

`of: <property>`

 | 

Read from the node this phandle property points to, e.g. `monitored-battery`. With `self`, the cells after the phandle, as many as the target’s `#<property>-cells`, are the specifier of its `provides` template, e.g. the DAI of a codec in `sound-dai`

 |
| 

`from: <property>`

 | 

Read from the enabled node that points at this one with this phandle property, e.g. the `simple-framebuffer` that names a display controller as its `display`

 |
| 

`entry`

 | 

Which phandle of an `of` property listing several, 0 by default, e.g. the DMA controllers of `dma-masters`

 |
| 

`child: <unit address or name>`

 | 

Read from a child, e.g. the memory on a controller, or from a descendant by a path of names, e.g. `panel/panel-timing`; a name without a unit address also finds a child that has one, e.g. `sdram` for `sdram@70000000`

 |
| 

`remote: <port>`

 | 

Read from the device connected to a port

 |
| 

`up: true`

 | 

Read from the parent, for a function of a block, or from the device a child of `children` is part of

 |
| 

`wrap`, `field`, `as`, `item`

 | 

Wrap the value in a macro, make it a designated initializer, take another kind from a provider, format list items

 |
| 

`values`

 | 

For `string`, the C of each value the property may take; for `compatible`, the C of each model

 |

A spec with `ids` maps the IDs a binding defines to the numbers of the driver, by the prefix of their names in two headers: the binding’s, and one of the driver’s where each name has the same suffix:

```
ids:clock:cell: 0# which cell of the specifierheader: dt-bindings/clock/vendor,soc-rcc.hprefix: RCC\_CLK\_values:header: pbl/drivers/clk/soc.hprefix: SOC\_CLK\_
```

What a node needs is checked at build time: a node with a missing property, a reference to a disabled node or to one whose driver is not enabled, or an unknown clock ID fails the build with the path of the node.

### Instance macros

An instance macro defines a registered device whose class object is the first member of the driver’s struct, with `PBL_DEVICE_INSTANCE()`: the device is `sym` with the type of its class, for any code, and `sym##_inst` with the type of the driver, for the driver. A driver with an interrupt connects it in the macro, with a priority from Kconfig. The arguments are what the hardware description gives, never an index into a table in the driver:

```
#define PBL\_I2C\_SOC\_DEFINE(sym, \_name, \_base, \_irq, \_clock, \_clock\_hz, \_pinctrl) \ PBL\_I2C\_BUS\_STATE\_DEFINE(sym); \ static struct pbl\_i2c\_soc\_state sym##\_soc\_state; \ PBL\_DEVICE\_INSTANCE(sym, struct pbl\_i2c\_soc, struct pbl\_i2c\_bus, bus){ \ .bus = PBL\_I2C\_BUS\_INIT(sym, \_name, nullptr, &pbl\_i2c\_soc\_ops), \ ... \ }; \ PBL\_IRQ\_CONNECT\_NUM(\_irq, CONFIG\_I2C\_SOC\_IRQ\_PRIO, pbl\_i2c\_soc\_irq\_handler, &sym##\_inst, 0)
```

The macro sits in the driver’s public header, with the ops, init and interrupt handler it names, so it stays usable from C, for boards without a tree. The driver includes its instances at its end, and defaults on from the tree:

```
#include PBL\_DT\_INSTANCES(vendor\_soc\_i2c)
```

```
config I2C_SOCbool "Vendor SoC I2C controller"default DT_HAS_VENDOR_SOC_I2C_ENABLED
```

### Initialization order

The devices a node refers to are initialized before its own: the provider of each clock, reset, DMA channel, GPIO, interrupt, PWM, mailbox and supply, and the devices reached with `self`, as a panel through a port. The generator lists them after the instance, and `pbl_device_init()` brings them up first, so the order of the device table does not matter:

```
PBL\_SENSOR\_VENDOR\_DEFINE(dt\_sensor, ...);PBL\_DEVICE\_DEPENDS(dt\_sensor, &dt\_sensor.dev, &dt\_ldo1.dev, &dt\_gpio0.dev, &dt\_rcc.dev,&dt\_timer1\_pwm.dev);
```

The parent of a device is left out, as the instance macro names it, and so are the devices of the same node, of the nodes above it and of the nodes inside it: a multi-function device brings its functions up from its own init. Devices that need each other fail the build.

## Using devices

Code reaches a labelled device as `dt_<label>`, declared in `devicetree/devices.h` with the type of its class:

```
#include \<devicetree/devices.h\>pbl\_display\_clear(&dt\_lcdc0);
```

Unlabelled devices can only be reached through other nodes, such as a sensor through its bus. Code that needs a kind of device rather than a particular one uses its role, such as `DISPLAY`; see [Roles](#devicetree-roles).

## Flash partitions

The partitions of a flash are a `fixed-partitions` node under it, as in Linux, each with a `label`. Code finds a partition by its label, which is the contract between the tree and the code using it.

A board defines only what any image needs: `code`, where an image runs from by default, and what has to stay whatever is flashed.

```
partitions {compatible = "fixed-partitions";#address-cells = \<1\>;#size-cells = \<1\>;partition@10000 {label = "code";reg = \<0x10000 0x3f0000\>;};};
```

An application lays out the rest in its overlay, deleting `code` when it runs from elsewhere.

The partitions of the flash serving the `flash` role become `devicetree/partitions.h`, with `PART_<LABEL>_OFFSET`, `PART_<LABEL>_SIZE` and `PART_<LABEL>` for each, as the C layouts of `include/pbl/board/` give them for boards without a tree. `CONFIG_BOARD_PARTITIONS_DT` selects them, and `pbl` reads the generated file to find a partition. Partitions on other flashes are only seen by Kconfig.

Kconfig reads the partitions of every flash through preprocessor functions: `$(dt_has_partition,LABEL)`, `$(dt_partition_offset,LABEL)` and `$(dt_partition_size,LABEL)`. Code using a partition depends on `$(has_partition,LABEL)`, which also holds on boards without a tree, whose C layout has every partition. The image is linked at `CONFIG_FLASH_OFFSET`, for `CONFIG_FW_FLASH_SIZE` bytes, which default to the `code` partition. An application that runs from another partition sets them from its label.

Kconfig reads other nodes by label the same way, so that the common symbols code can also set by hand default to the tree when it has the node:

- `$(dt_has_nodelabel,LABEL)`: `y` if a node has the label;

- `$(dt_nodelabel_reg_addr,LABEL[,INDEX])` and `$(dt_nodelabel_reg_size,LABEL[,INDEX])`: address and size of its `reg` entry, the first one by default, the address translated through the `ranges` above;

- `$(dt_memory_free_addr,LABEL)` and `$(dt_memory_free_size,LABEL)`: the largest span of a memory node no enabled `/reserved-memory` region covers.

`CONFIG_SRAM_BASE` and `CONFIG_SRAM_SIZE`, the RAM the firmware lays out, default to the free part of the `sram0` memory node. RAM set aside for another use, as retained RAM or memory shared with another core, is a `/reserved-memory` region, which its users name by label.

## Idle states

The states a CPU idles in beyond the wait for interrupt are `arm,idle-state` nodes in the `idle-states` node of `/cpus`, as in Linux, with the times the SoC takes to enter and leave each and the shortest idle it pays off for. The CPU lists them in `cpu-idle-states`:

```
cpus {#address-cells = \<1\>;#size-cells = \<0\>;cpu0: cpu@0 {compatible = "arm,cortex-m33";device\_type = "cpu";reg = \<0\>;cpu-idle-states = \<&deepsleep\>;};idle-states {deepsleep: cpu-sleep-0 {compatible = "arm,idle-state";entry-latency-us = \<200\>;exit-latency-us = \<500\>;min-residency-us = \<10000\>;};};};
```

They become `devicetree/idle_states.h`, with `PBL_DT_IDLE_STATE_<LABEL>_ENTRY_LATENCY_US`, `_EXIT_LATENCY_US` and `_MIN_RESIDENCY_US` for each labelled state. The SoC, which knows how to enter each state, fills its [idle states](https://developer.repebble.com/pebbleos/docs/kernel/idle.md) from them with `PBL_US_TO_TICKS_CEIL()`. A board overrides the times of a state when its crystal or its flash take longer to come back.

## Reserved memory

Memory set aside for one device, as in Linux, is a child of `/reserved-memory` that the device points at with `memory-region`, as the framebuffer of a display too large for the heap:

```
/ {reserved-memory {framebuffer: framebuffer@60000000 {reg = \<0x60000000 0x55c00\>;};};};&lcdc1 {memory-region = \<&framebuffer\>;};
```

The driver takes its base and size with `reg` and `size` read `of: memory-region`, and with `memory: memory-region` the RAM the region is in, when that is a device, as a PSRAM in the window of its controller or an SDRAM under its controller, so that it can keep it powered. A region in a RAM whose driver is not enabled fails the build. Every region also becomes `devicetree/reserved_memory.h`, whose `PBL_DT_RESERVED_MEMORY_FOREACH(fn)` calls `fn(base, size)` for each: the scratch heap leaves those in the external RAM out.

## Registers before devices

Code that runs before any device is up, as the SoC’s early init, its reset path or the kernel timer, takes the registers of the blocks it touches from the tree too. A `*.regs.yaml` next to it names their labels, and the Kconfig symbol of that code:

```
config: SOC\_SF32LB52labels: [hpsys\_rcc, pmuc]
```

When the symbol is set, `devicetree/regs.h` has `PBL_DT_REG_<LABEL>` and `PBL_DT_SIZE_<LABEL>` for the first `reg` entry of each, translated through the `ranges` above as for instances. A label may also name another entry, as `{label: flash0, reg: mem}`, which gives `PBL_DT_REG_FLASH0_MEM` and `PBL_DT_SIZE_FLASH0_MEM` for the entry of that name in `reg-names`. The node may be disabled, as its registers are there all the same. Only the labels listed get a constant: everything else reaches the tree through its instance.

A property code needs before devices, or without any, is listed the same way under `props`, and becomes `PBL_DT_PROP_<LABEL>_<PROPERTY>`, from its one cell:

```
config: CPU\_CORTEX\_Mprops:- label: nvicprop: arm,num-irq-priority-bits
```

Code driving whichever of several instances the board enables, as the system timer on the LPTIM each core of the STM32H747 leaves to the other, names its compatible instead:

```
config: TIMER\_STM32\_LPTIMcompatible: st,stm32-lptimer-timer
```

The tree must enable exactly one node of it. `PBL_DT_REG_<COMPATIBLE>` and `PBL_DT_SIZE_<COMPATIBLE>` are its first `reg` entry, `PBL_DT_IRQ_<COMPATIBLE>` its first interrupt, a bare number for `PBL_IRQ_CONNECT_NUM()`, and `PBL_DT_CLK_<COMPATIBLE>` the specifier cell of its first clock, each when it has them. A function of a multi-function device, as the `timer` child of an LPTIM, has those of its parent.

## Tests

The generator has unit tests, run on the host:

```
python3 -m pytest tools/devicetree/tests
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/development/build\_system/devicetree.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/development/build_system/devicetree.md).


---


---

# Flash: Geometry and reads

Source: https://developer.repebble.com/pebbleos/docs/samples/drivers/flash/

This sample prints the geometry of the board’s storage flash, the `FLASH` device, reads its first 64 KiB in chunks and checks the CRC-32 of what it read against the one `pbl_flash_crc32()` computes over the same range. It also checks whether the last subsector is erased.

It only reads: the flash holds the firmware and its data, and has no area a sample could erase on every board. Writing takes an erased range, from `pbl_flash_erase()`, then `pbl_flash_write()`; code that stores data uses the board’s partitions (`pbl/board/partitions.h`).

Run:

`pbl samples samples/drivers/flash`

Boards:

every board

## Sources

src/main.c

```
#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/crc/crc.h\>#include \<pbl/drivers/flash.h\>#include \<pbl/kernel/time.h\>#include \<pbl/util/math.h\>#define CHUNK 256U#define CHECK\_LEN (64U \* 1024U)static uint8\_t s\_buf[CHUNK];/\* \* Only reads: the flash holds the board's firmware and data, and has no area a sample may \* erase. Writing takes an erased range: pbl\_flash\_erase() first, then pbl\_flash\_write(). \*/int main(void) {const struct pbl\_flash\_geometry \*geo = pbl\_flash\_get\_geometry(FLASH);uint32\_t len = PBL\_MIN(CHECK\_LEN, geo-\>size);uint32\_t crc = 0U;uint64\_t start;int ret;printf("flash: %d KiB, pages of %d bytes\n", (int)(geo-\>size / 1024U), (int)geo-\>page\_size);printf("flash: erases %d KiB sectors and %d KiB subsectors\n", (int)(geo-\>sector\_size / 1024U),(int)(geo-\>subsector\_size / 1024U));/\* Addresses are offsets from the first byte of the flash. \*/start = pbl\_uptime\_ms();for (uint32\_t addr = 0U; addr \< len; addr += CHUNK) {ret = pbl\_flash\_read(FLASH, addr, s\_buf, CHUNK);if (ret != 0) {fprintf(stderr, "flash: read at %d failed (%d)\n", (int)addr, ret);return ret;}crc = pbl\_crc32(crc, s\_buf, CHUNK);}printf("flash: read %d KiB in %d ms\n", (int)(len / 1024U), (int)(pbl\_uptime\_ms() - start));printf("flash: CRC-32 0x%08x\n", (unsigned int)crc);/\* The class can checksum a range itself, without a buffer of the caller. \*/printf("flash: the same as the class computes: %s\n",crc == pbl\_flash\_crc32(FLASH, 0U, len) ? "yes" : "no");printf("flash: last subsector erased: %s\n",pbl\_flash\_is\_erased(FLASH, geo-\>size - geo-\>subsector\_size, geo-\>subsector\_size) ? "yes": "no");printf("Sample done\n");return 0;}
```

## Output

```
flash: \d+ KiB, pages of \d+ bytes
flash: erases \d+ KiB sectors and \d+ KiB subsectors
flash: read \d+ KiB in \d+ ms
flash: CRC-32 0x[0-9a-f]+
flash: the same as the class computes: yes
flash: last subsector erased: (yes|no)
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/drivers/flash.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/drivers/flash.md).


---


---

# Kernel

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/

Samples of the [kernel](https://developer.repebble.com/pebbleos/docs/kernel.md) objects, in `samples/kernel`.

- [Kernel: Threads](https://developer.repebble.com/pebbleos/docs/samples/kernel/threads.md)
- [Kernel: Mutexes](https://developer.repebble.com/pebbleos/docs/samples/kernel/mutex.md)
- [Kernel: Semaphores](https://developer.repebble.com/pebbleos/docs/samples/kernel/semaphore.md)
- [Kernel: Message queues](https://developer.repebble.com/pebbleos/docs/samples/kernel/msgq.md)
- [Kernel: Poll groups](https://developer.repebble.com/pebbleos/docs/samples/kernel/poll.md)
- [Kernel: Timers](https://developer.repebble.com/pebbleos/docs/samples/kernel/timer.md)
- [Kernel: Work queues](https://developer.repebble.com/pebbleos/docs/samples/kernel/work.md)
- [Kernel: Delayed work](https://developer.repebble.com/pebbleos/docs/samples/kernel/delayed_work.md)
- [Kernel: Heaps](https://developer.repebble.com/pebbleos/docs/samples/kernel/heap.md)
- [Kernel: Time](https://developer.repebble.com/pebbleos/docs/samples/kernel/time.md)
- [Kernel: Idle states](https://developer.repebble.com/pebbleos/docs/samples/kernel/idle.md)
- [Classic synchronization problems](https://developer.repebble.com/pebbleos/docs/samples/kernel/classic.md)

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/index.md).


---


---

# Kernel

Source: https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/

The [kernel samples](https://developer.repebble.com/pebbleos/docs/samples/kernel.md) in Rust, in `samples/rust/kernel`.

- [Rust: Threads](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/threads.md)
- [Rust: Mutexes](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/mutex.md)
- [Rust: Semaphores](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/semaphore.md)
- [Rust: Message queues](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/msgq.md)
- [Rust: Poll groups](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/poll.md)
- [Rust: Timers](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/timer.md)
- [Rust: Work queues](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/work.md)
- [Rust: Delayed work](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/delayed_work.md)
- [Rust: Heaps](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/heap.md)
- [Rust: Time](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/time.md)
- [Classic synchronization problems](https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/classic.md)

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/rust/kernel/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/rust/kernel/index.md).


---


---

# Kernel: Delayed work

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/delayed_work/

This sample runs work after a delay, in three common shapes: a debounce, where every edge of a button pushes the work back; a timeout, which keeps its first delay; and a heartbeat that schedules itself again without drifting, until it is canceled.

`pbl_delayed_work_cancel_sync()` returns with the heartbeat stopped for good, although its function schedules it again: what a driver calls before freeing the object the work lives in.

Run:

`pbl samples samples/kernel/delayed_work`

Boards:

every board

## Sources

src/main.c

```
#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/work.h\>#define DEBOUNCE\_MS 200#define HEARTBEAT\_MS 20static unsigned int s\_presses;static unsigned int s\_heartbeats;static void prv\_button\_settled(struct pbl\_work \*work) {s\_presses++;printf("button: settled, press %u\n", s\_presses);}static void prv\_heartbeat(struct pbl\_work \*work);static PBL\_DELAYED\_WORK\_DEFINE(s\_debounce, prv\_button\_settled);static PBL\_DELAYED\_WORK\_DEFINE(s\_heartbeat, prv\_heartbeat);/\* Unlike a timer callback this runs on a thread, and may block or take locks. \*/static void prv\_heartbeat(struct pbl\_work \*work) {s\_heartbeats++;/\* Counts from the last expiry, not from now, so the period does not drift. \*/pbl\_delayed\_work\_schedule\_next(&s\_heartbeat, pbl\_ms\_to\_ticks(HEARTBEAT\_MS));}/\* What a button interrupt would do on every edge, bounces included. \*/static void prv\_button\_edge(void) {pbl\_delayed\_work\_reschedule(&pbl\_sys\_workq, &s\_debounce, PBL\_MSEC(DEBOUNCE\_MS));}int main(void) {bool kept;printf("main: five edges 5 ms apart, each pushing the work back\n");for (unsigned int i = 0; i \< 5; i++) {prv\_button\_edge();pbl\_sleep\_ms(5);}pbl\_sleep\_ms(2 \* DEBOUNCE\_MS);/\* schedule() keeps a delay that is running, where reschedule() replaces it. \*/pbl\_delayed\_work\_schedule(&pbl\_sys\_workq, &s\_debounce, PBL\_MSEC(DEBOUNCE\_MS));kept = !pbl\_delayed\_work\_schedule(&pbl\_sys\_workq, &s\_debounce, PBL\_SEC(10));printf("main: scheduled twice, first delay kept: %s\n", kept ? "yes" : "no");pbl\_sleep\_ms(2 \* DEBOUNCE\_MS);pbl\_delayed\_work\_schedule(&pbl\_sys\_workq, &s\_heartbeat, PBL\_MSEC(HEARTBEAT\_MS));pbl\_sleep\_ms(5 \* HEARTBEAT\_MS + HEARTBEAT\_MS / 2);/\* Stops it for good, even though its function schedules it again. \*/pbl\_delayed\_work\_cancel\_sync(&s\_heartbeat);printf("main: heartbeat stopped after %u beats, pending: %s\n", s\_heartbeats,pbl\_delayed\_work\_is\_pending(&s\_heartbeat) ? "yes" : "no");printf("Sample done\n");return 0;}
```

## Output

```
main: five edges 5 ms apart, each pushing the work back
button: settled, press 1
main: scheduled twice, first delay kept: yes
button: settled, press 2
main: heartbeat stopped after \d beats, pending: no
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/delayed\_work.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/delayed_work.md).


---


---

# Kernel: Heaps

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/heap/

This sample gives a 2 KiB buffer a heap of its own, with a mutex as its lock, and watches its usage: full, then with every other block freed, where plenty of memory is free but no block of twice the size fits, then empty again.

Sizes include a header per block, and differ between a watch and the native build. For memory that needs no bound of its own, `pbl_malloc()` allocates from the kernel heap.

Run:

`pbl samples samples/kernel/heap`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/kernel/compiler.h\>#include \<pbl/kernel/heap.h\>#include \<pbl/kernel/mutex.h\>#include \<pbl/util/size.h\>#define CALLER ((uintptr\_t)PBL\_RETURN\_ADDRESS(0))#define BLOCK\_SIZE 100U/\* A heap of its own bounds what one user can take, here a 2 KiB cache. \*/static uint8\_t s\_region[2048];static struct pbl\_heap s\_heap;static PBL\_MUTEX\_DEFINE(s\_heap\_mutex);static void prv\_lock(void \*ctx) {pbl\_mutex\_lock(ctx, PBL\_FOREVER);}static void prv\_unlock(void \*ctx) {pbl\_mutex\_unlock(ctx);}static void prv\_log\_usage(const char \*when) {unsigned int used;unsigned int free;unsigned int max\_free;pbl\_heap\_stats(&s\_heap, &used, &free, &max\_free);printf("heap: %s: %u used, %u free, largest free block %u\n", when, used, free, max\_free);}int main(void) {void \*blocks[32];size\_t num\_blocks = 0;char \*name;void \*big;pbl\_heap\_init(&s\_heap, s\_region, s\_region + sizeof(s\_region), false);/\* Heaps do not lock on their own: one used from several threads is given a lock. \*/pbl\_heap\_set\_lock(&s\_heap, (struct pbl\_heap\_lock){.lock = prv\_lock,.unlock = prv\_unlock,.ctx = &s\_heap\_mutex,});prv\_log\_usage("empty");name = pbl\_heap\_strdup(&s\_heap, "a string on the heap", CALLER);if (name == NULL) {fprintf(stderr, "heap: out of memory\n");return -ENOMEM;}printf("heap: block is in the heap: %s, allocated: %s\n",pbl\_heap\_contains(&s\_heap, name) ? "yes" : "no",pbl\_heap\_is\_allocated(&s\_heap, name) ? "yes" : "no");pbl\_heap\_free(&s\_heap, name, CALLER);/\* Allocation fails with NULL, which the caller handles. \*/while (num\_blocks \< PBL\_ARRAY\_SIZE(blocks)) {blocks[num\_blocks] = pbl\_heap\_alloc(&s\_heap, BLOCK\_SIZE, CALLER);if (blocks[num\_blocks] == NULL) {break;}num\_blocks++;}printf("heap: full after %u blocks of %u bytes\n", (unsigned int)num\_blocks, BLOCK\_SIZE);prv\_log\_usage("full");/\* Every other block freed: plenty of memory in total, but in pieces. \*/for (size\_t i = 0; i \< num\_blocks; i += 2) {pbl\_heap\_free(&s\_heap, blocks[i], CALLER);}prv\_log\_usage("every other block freed");big = pbl\_heap\_alloc(&s\_heap, 2 \* BLOCK\_SIZE, CALLER);printf("heap: %u bytes from a fragmented heap: %s\n", 2 \* BLOCK\_SIZE,big == NULL ? "refused" : "allocated");/\* Freed neighbors merge, so the pieces become one block again. \*/for (size\_t i = 1; i \< num\_blocks; i += 2) {pbl\_heap\_free(&s\_heap, blocks[i], CALLER);}prv\_log\_usage("all freed");printf("heap: least memory it ever had left: %u of %u bytes\n",(unsigned int)pbl\_heap\_min\_headroom(&s\_heap), (unsigned int)pbl\_heap\_size(&s\_heap));printf("Sample done\n");return 0;}
```

## Output

```
heap: empty: 0 used, \d+ free, largest free block \d+
heap: block is in the heap: yes, allocated: yes
heap: full after \d+ blocks of 100 bytes
heap: full: \d+ used, \d+ free, largest free block \d+
heap: every other block freed: \d+ used, \d+ free, largest free block \d+
heap: 200 bytes from a fragmented heap: refused
heap: all freed: 0 used, \d+ free, largest free block \d+
heap: least memory it ever had left: \d+ of \d+ bytes
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/heap.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/heap.md).


---


---

# Kernel: Idle states

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/idle/

This sample sleeps and reads how long the CPU spent in its shallowest [idle state](https://developer.repebble.com/pebbleos/docs/kernel/idle.md) meanwhile. It then blocks that state, as a driver does while its peripheral cannot take it, and sleeps again: the CPU keeps running.

Idle states need `CONFIG_CPU_IDLE`, which the sample enables in its `prj.conf`.

Run:

`pbl samples samples/kernel/idle`

Boards:

every board

## Sources

src/main.c

```
#include \<stddef.h\>#include \<stdint.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/idle.h\>#include \<pbl/logging/logging.h\>#define SLEEP\_MS 200/\* The shallowest idle state, which every SoC has. SoCs name theirs in pbl/soc. \*/#define STATE 0/\* Time in every state: the CPU idles in the deepest one worth it, which depends on the SoC. \*/static uint64\_t prv\_idle\_us(void) {uint64\_t us = 0U;for (size\_t i = 0U; i \< pbl\_soc\_num\_idle\_states; i++) {us += pbl\_idle\_residency\_us((pbl\_idle\_state\_id\_t)i);}return us;}static uint64\_t prv\_idle\_us\_while\_sleeping(void) {uint64\_t before\_us = prv\_idle\_us();pbl\_sleep\_ms(SLEEP\_MS);return prv\_idle\_us() - before\_us;}int main(void) {uint64\_t idle\_us;/\* With nothing to run, the CPU idles until the sleep is over. \*/idle\_us = prv\_idle\_us\_while\_sleeping();PBL\_LOG\_INFO("main: idled for most of a %d ms sleep: %s", SLEEP\_MS,idle\_us \> SLEEP\_MS \* 1000 / 2 ? "yes" : "no");/\* A driver blocks a state its peripheral does not work in, while it is busy. Blocking the \* shallowest one keeps the CPU running. \*/pbl\_idle\_state\_block(STATE);idle\_us = prv\_idle\_us\_while\_sleeping();pbl\_idle\_state\_release(STATE);PBL\_LOG\_INFO("main: idled for any of a %d ms sleep with the state blocked: %s", SLEEP\_MS,idle\_us \> 0 ? "yes" : "no");PBL\_LOG\_INFO("Sample done");return 0;}
```

## Output

```
main: idled for most of a 200 ms sleep: yes
main: idled for any of a 200 ms sleep with the state blocked: no
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/idle.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/idle.md).


---


---

# Kernel: Message queues

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/msgq/

This sample passes samples from a producer thread to `main()` through a queue of two messages. The producer blocks when the queue is full, so the consumer sets the pace. It then shows what a full queue answers to a caller that does not wait, and how an urgent message gets ahead of the others.

The consumer stops on the first `pbl_msgq_get()` that times out. Messages are copied, so the producer builds each one on its stack. The [bounded buffer sample](https://developer.repebble.com/pebbleos/docs/samples/kernel/classic/bounded_buffer.md) builds the same thing from semaphores.

Run:

`pbl samples samples/kernel/msgq`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<inttypes.h\>#include \<stdio.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/kernel/thread.h\>#define QUEUE\_LEN 2#define NUM\_SAMPLES 5struct sample {uint32\_t seq;int32\_t value;};/\* Messages are copied in and out, so the queue owns all the storage it needs. \*/static PBL\_MSGQ\_DEFINE(s\_samples, sizeof(struct sample), QUEUE\_LEN);PBL\_THREAD\_STACK\_DEFINE(s\_producer\_stack, 1024);static struct pbl\_thread s\_producer;static void prv\_producer(void \*arg) {for (uint32\_t seq = 0; seq \< NUM\_SAMPLES; seq++) {const struct sample sample = {.seq = seq, .value = (int32\_t)seq \* 10};/\* Blocks while the queue is full: a slow consumer slows the producer down. \*/int ret = pbl\_msgq\_put(&s\_samples, &sample, PBL\_FOREVER);if (ret != 0) {fprintf(stderr, "producer: put failed (%d)\n", ret);return;}}}static int prv\_consume(void) {uint32\_t received = 0;struct sample sample;int ret;for (;;) {ret = pbl\_msgq\_get(&s\_samples, &sample, PBL\_MSEC(100));if (ret == -EAGAIN) {break;} else if (ret != 0) {return ret;}printf("consumer: sample %" PRIu32 " = %" PRId32 "\n", sample.seq, sample.value);received++;}printf("consumer: no sample for 100 ms, %" PRIu32 " received\n", received);return received == NUM\_SAMPLES ? 0 : -EIO;}static int prv\_jump\_the\_queue(void) {const struct sample routine = {.seq = 100};const struct sample urgent = {.seq = 999};struct sample sample;int ret;ret = pbl\_msgq\_put(&s\_samples, &routine, PBL\_NO\_WAIT);if (ret != 0) {return ret;}ret = pbl\_msgq\_put\_front(&s\_samples, &urgent, PBL\_NO\_WAIT);if (ret != 0) {return ret;}/\* The queue is full: without waiting, a third message is refused. \*/ret = pbl\_msgq\_put(&s\_samples, &routine, PBL\_NO\_WAIT);printf("main: put on a full queue returns %s\n", ret == -EBUSY ? "-EBUSY" : "something else");ret = pbl\_msgq\_get(&s\_samples, &sample, PBL\_NO\_WAIT);if (ret != 0) {return ret;}printf("main: sample %" PRIu32 " was put last and comes out first\n", sample.seq);pbl\_msgq\_purge(&s\_samples);return 0;}int main(void) {const struct pbl\_thread\_attr attr = {.name = "producer",.entry = prv\_producer,.prio = CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO - 1,.privileged = true,.stack = s\_producer\_stack,.stack\_size = sizeof(s\_producer\_stack),};struct sample sample;int ret;pbl\_thread\_create(&s\_producer, &attr);/\* Let the producer run until the queue stops it. \*/pbl\_thread\_sleep(PBL\_MSEC(50));printf("main: producer is blocked with %" PRIu32 " of %u samples queued\n",pbl\_msgq\_num\_used(&s\_samples), NUM\_SAMPLES);ret = pbl\_msgq\_peek(&s\_samples, &sample);if (ret != 0) {fprintf(stderr, "main: peek failed (%d)\n", ret);return ret;}printf("main: sample %" PRIu32 " is next, and still queued\n", sample.seq);ret = prv\_consume();if (ret != 0) {fprintf(stderr, "main: consuming failed (%d)\n", ret);return ret;}ret = prv\_jump\_the\_queue();if (ret != 0) {fprintf(stderr, "main: jumping the queue failed (%d)\n", ret);return ret;}printf("Sample done\n");return 0;}
```

## Output

```
main: producer is blocked with 2 of 5 samples queued
main: sample 0 is next, and still queued
consumer: sample 0 = 0
consumer: sample 1 = 10
consumer: sample 2 = 20
consumer: sample 3 = 30
consumer: sample 4 = 40
consumer: no sample for 100 ms, 5 received
main: put on a full queue returns -EBUSY
main: sample 999 was put last and comes out first
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/msgq.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/msgq.md).


---


---

# Kernel: Mutexes

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/mutex/

This sample has two threads add to a balance in two steps, a read and a write, with the other thread getting in between. Without the mutex half of the deposits are lost. It then waits for a mutex held elsewhere with a time limit, and locks one twice.

Mutexes are recursive and inherit priority; the [priority inversion sample](https://developer.repebble.com/pebbleos/docs/samples/kernel/classic/priority_inversion.md) shows why the latter matters. They cannot be used from interrupts, where a [semaphore](https://developer.repebble.com/pebbleos/docs/samples/kernel/semaphore.md) is the tool.

Run:

`pbl samples samples/kernel/mutex`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/mutex.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/thread.h\>#define DEPOSITS 100#define WORKER\_PRIO (CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO - 1)struct account {struct pbl\_mutex lock;bool use\_lock;unsigned int balance;};static struct account s\_account = {.lock = PBL\_MUTEX\_INITIALIZER};static PBL\_SEM\_DEFINE(s\_holder\_release, 0, 1);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_a, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_b, 1024);static struct pbl\_thread s\_thread\_a;static struct pbl\_thread s\_thread\_b;static void prv\_deposit(struct account \*account) {if (account-\>use\_lock) {pbl\_mutex\_lock(&account-\>lock, PBL\_FOREVER);}unsigned int balance = account-\>balance;/\* Stands for being preempted between the read and the write. \*/pbl\_thread\_yield();account-\>balance = balance + 1;if (account-\>use\_lock) {pbl\_mutex\_unlock(&account-\>lock);}}static void prv\_depositor(void \*arg) {for (unsigned int i = 0; i \< DEPOSITS; i++) {prv\_deposit(arg);}}static void prv\_holder(void \*arg) {struct account \*account = arg;pbl\_mutex\_lock(&account-\>lock, PBL\_FOREVER);pbl\_sem\_take(&s\_holder\_release, PBL\_FOREVER);pbl\_mutex\_unlock(&account-\>lock);}static void prv\_start(struct pbl\_thread \*t, const char \*name, pbl\_thread\_entry\_t entry, void \*stack,size\_t stack\_size) {const struct pbl\_thread\_attr attr = {.name = name,.entry = entry,.arg = &s\_account,.prio = WORKER\_PRIO,.privileged = true,.stack = stack,.stack\_size = stack\_size,};pbl\_thread\_create(t, &attr);}static int prv\_join(const struct pbl\_thread \*t) {return PBL\_POLL\_SLEEP\_MS(pbl\_thread\_state(t) == PBL\_THREAD\_DEAD, 1, 1000);}static int prv\_run\_depositors(bool use\_lock) {int ret;s\_account.balance = 0;s\_account.use\_lock = use\_lock;prv\_start(&s\_thread\_a, "a", prv\_depositor, s\_stack\_a, sizeof(s\_stack\_a));prv\_start(&s\_thread\_b, "b", prv\_depositor, s\_stack\_b, sizeof(s\_stack\_b));ret = prv\_join(&s\_thread\_a);if (ret == 0) {ret = prv\_join(&s\_thread\_b);}if (ret != 0) {fprintf(stderr, "main: depositors did not end (%d)\n", ret);return ret;}printf("main: %s the lock, balance is %u after %u deposits\n", use\_lock ? "with" : "without",s\_account.balance, 2 \* DEPOSITS);return 0;}int main(void) {int ret;ret = prv\_run\_depositors(false);if (ret != 0) {return ret;}ret = prv\_run\_depositors(true);if (ret != 0) {return ret;}/\* A lock held elsewhere for long is better waited for with a limit. \*/prv\_start(&s\_thread\_a, "holder", prv\_holder, s\_stack\_a, sizeof(s\_stack\_a));pbl\_sleep\_ms(10);ret = pbl\_mutex\_lock(&s\_account.lock, PBL\_MSEC(10));printf("main: lock held by another thread, 10 ms wait returns %s\n",ret == -EAGAIN ? "-EAGAIN" : "something else");pbl\_sem\_give(&s\_holder\_release);ret = pbl\_mutex\_lock(&s\_account.lock, PBL\_FOREVER);if (ret != 0) {fprintf(stderr, "main: cannot take the released lock (%d)\n", ret);return ret;}/\* The owner may lock again, e.g. in a function called with the lock held. \*/pbl\_mutex\_lock(&s\_account.lock, PBL\_FOREVER);pbl\_mutex\_unlock(&s\_account.lock);printf("main: locked twice, unlocked once, still the owner: %s\n",pbl\_mutex\_is\_owner(&s\_account.lock) ? "yes" : "no");pbl\_mutex\_unlock(&s\_account.lock);printf("Sample done\n");return 0;}
```

## Output

```
main: without the lock, balance is \d+ after 200 deposits
main: with the lock, balance is 200 after 200 deposits
main: lock held by another thread, 10 ms wait returns -EAGAIN
main: locked twice, unlocked once, still the owner: yes
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/mutex.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/mutex.md).


---


---

# Kernel: Poll groups

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/poll/

This sample is an event loop: one thread that waits on a queue of button events and a queue of accelerometer samples at once, each with its own message type, and handles whichever has something.

The wait returns the queue and leaves the message in it, so the loop receives it with the type that queue carries.

Run:

`pbl samples samples/kernel/poll`

Boards:

every board

## Sources

src/main.c

```
#include \<inttypes.h\>#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/kernel/poll.h\>#include \<pbl/kernel/thread.h\>struct button\_event {uint8\_t button;bool pressed;};struct accel\_sample {int16\_t x;int16\_t y;int16\_t z;};/\* One queue per source, each with its own message type and depth. \*/static PBL\_MSGQ\_DEFINE(s\_buttons, sizeof(struct button\_event), 4);static PBL\_MSGQ\_DEFINE(s\_accel, sizeof(struct accel\_sample), 8);static PBL\_POLL\_GROUP\_DEFINE(s\_events);PBL\_THREAD\_STACK\_DEFINE(s\_source\_stack, 1024);static struct pbl\_thread s\_source;static void prv\_source(void \*arg) {const struct button\_event press = {.button = 1, .pressed = true};const struct button\_event release = {.button = 1, .pressed = false};const struct accel\_sample sample = {.x = 10, .y = -20, .z = 1000};pbl\_msgq\_put(&s\_buttons, &press, PBL\_FOREVER);pbl\_sleep\_ms(10);pbl\_msgq\_put(&s\_accel, &sample, PBL\_FOREVER);pbl\_sleep\_ms(10);pbl\_msgq\_put(&s\_buttons, &release, PBL\_FOREVER);}static void prv\_handle(struct pbl\_msgq \*q) {/\* The wait leaves the message in its queue. \*/if (q == &s\_buttons) {struct button\_event event;if (pbl\_msgq\_get(q, &event, PBL\_NO\_WAIT) == 0) {printf("loop: button %u %s\n", event.button, event.pressed ? "pressed" : "released");}} else if (q == &s\_accel) {struct accel\_sample sample;if (pbl\_msgq\_get(q, &sample, PBL\_NO\_WAIT) == 0) {printf("loop: accel %d %d %d\n", sample.x, sample.y, sample.z);}}}int main(void) {const struct pbl\_thread\_attr attr = {.name = "source",.entry = prv\_source,.prio = CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO - 1,.privileged = true,.stack = s\_source\_stack,.stack\_size = sizeof(s\_source\_stack),};/\* Queues join before the first wait, and for good. \*/pbl\_poll\_group\_add(&s\_events, &s\_buttons);pbl\_poll\_group\_add(&s\_events, &s\_accel);pbl\_thread\_create(&s\_source, &attr);for (;;) {struct pbl\_msgq \*q = pbl\_poll\_group\_wait(&s\_events, PBL\_MSEC(100));if (q == NULL) {printf("loop: nothing for 100 ms\n");break;}prv\_handle(q);}printf("Sample done\n");return 0;}
```

## Output

```
loop: button 1 pressed
loop: accel 10 -20 1000
loop: button 1 released
loop: nothing for 100 ms
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/poll.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/poll.md).


---


---

# Kernel: Semaphores

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/semaphore/

This sample uses a semaphore in its two roles. As a signal, an interrupt (a timer callback here) tells a waiting thread that a transfer is done, and the thread gives up if it is not told in time. As a counter, it lets four workers share two channels.

A give from an interrupt never blocks. The second transfer times out, and stops the timer so a late interrupt cannot signal the next one.

Run:

`pbl samples samples/kernel/semaphore`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/mutex.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/thread.h\>#include \<pbl/kernel/timer.h\>#include \<pbl/util/size.h\>#define NUM\_WORKERS 4#define NUM\_CHANNELS 2/\* Binary: an interrupt tells a thread that what it waits for has happened. \*/static PBL\_SEM\_DEFINE(s\_transfer\_done, 0, 1);/\* Counting: as many tokens as there are channels to share. \*/static PBL\_SEM\_DEFINE(s\_channels, NUM\_CHANNELS, NUM\_CHANNELS);static PBL\_MUTEX\_DEFINE(s\_stats\_lock);static unsigned int s\_busy\_channels;static unsigned int s\_max\_busy\_channels;PBL\_THREAD\_STACK\_DEFINE(s\_stack\_0, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_1, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_2, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_3, 1024);static struct pbl\_thread s\_workers[NUM\_WORKERS];/\* Runs in the tick interrupt, standing for the one of a peripheral. \*/static void prv\_transfer\_isr(struct pbl\_timer \*timer) {pbl\_sem\_give(&s\_transfer\_done);}static struct pbl\_timer s\_transfer\_timer = PBL\_TIMER\_INITIALIZER(prv\_transfer\_isr);static int prv\_transfer(uint32\_t duration\_ms) {pbl\_timer\_start(&s\_transfer\_timer, PBL\_MSEC(duration\_ms));if (pbl\_sem\_take(&s\_transfer\_done, PBL\_MSEC(100)) != 0) {pbl\_timer\_stop(&s\_transfer\_timer);return -ETIMEDOUT;}return 0;}static void prv\_worker(void \*arg) {pbl\_sem\_take(&s\_channels, PBL\_FOREVER);pbl\_mutex\_lock(&s\_stats\_lock, PBL\_FOREVER);s\_busy\_channels++;if (s\_busy\_channels \> s\_max\_busy\_channels) {s\_max\_busy\_channels = s\_busy\_channels;}pbl\_mutex\_unlock(&s\_stats\_lock);pbl\_sleep\_ms(20);pbl\_mutex\_lock(&s\_stats\_lock, PBL\_FOREVER);s\_busy\_channels--;pbl\_mutex\_unlock(&s\_stats\_lock);pbl\_sem\_give(&s\_channels);}int main(void) {void \*const stacks[NUM\_WORKERS] = {s\_stack\_0, s\_stack\_1, s\_stack\_2, s\_stack\_3};int ret;ret = prv\_transfer(10);printf("main: 10 ms transfer returns %d\n", ret);ret = prv\_transfer(5000);printf("main: 5 s transfer returns %s\n", ret == -ETIMEDOUT ? "-ETIMEDOUT" : "other");for (unsigned int i = 0; i \< NUM\_WORKERS; i++) {const struct pbl\_thread\_attr attr = {.name = "worker",.entry = prv\_worker,.prio = CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO - 1,.privileged = true,.stack = stacks[i],.stack\_size = sizeof(s\_stack\_0),};pbl\_thread\_create(&s\_workers[i], &attr);}for (unsigned int i = 0; i \< NUM\_WORKERS; i++) {ret = PBL\_POLL\_SLEEP\_MS(pbl\_thread\_state(&s\_workers[i]) == PBL\_THREAD\_DEAD, 1, 1000);if (ret != 0) {fprintf(stderr, "main: worker %u did not end (%d)\n", i, ret);return ret;}}printf("main: %u workers shared %u channels, at most %u busy at once\n", NUM\_WORKERS,NUM\_CHANNELS, s\_max\_busy\_channels);printf("main: %u channels free again\n", (unsigned int)pbl\_sem\_count(&s\_channels));printf("Sample done\n");return 0;}
```

## Output

```
main: 10 ms transfer returns 0
main: 5 s transfer returns -ETIMEDOUT
main: 4 workers shared 2 channels, at most 2 busy at once
main: 2 channels free again
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/semaphore.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/semaphore.md).


---


---

# Kernel: Threads

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/threads/

This sample creates three [threads](https://developer.repebble.com/pebbleos/docs/kernel/threads.md) from `main()`: one of higher priority, which runs to its end before `pbl_thread_create()` returns, and two of lower priority, which only run once `main()` blocks and then take turns by yielding.

`ping` and `pong` have the same priority, so the kernel also switches between them on every tick: their lines usually alternate, but only the totals are guaranteed.

Run:

`pbl samples samples/kernel/threads`

Boards:

every board

## Sources

src/main.c

```
#include \<stdio.h\>#include \<pbl/kernel/thread.h\>#define ROUNDS 3/\* main() runs at CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO: one thread above it, two below. \*/#define URGENT\_PRIO (CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO + 1)#define PEER\_PRIO (CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO - 1)PBL\_THREAD\_STACK\_DEFINE(s\_urgent\_stack, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_ping\_stack, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_pong\_stack, 1024);static struct pbl\_thread s\_urgent;static struct pbl\_thread s\_ping;static struct pbl\_thread s\_pong;static void prv\_urgent(void \*arg) {printf("urgent: preempted main, which is still inside pbl\_thread\_create()\n");}static void prv\_peer(void \*arg) {unsigned int \*rounds = arg;const char \*name = pbl\_thread\_name(pbl\_thread\_current());for (\*rounds = 0; \*rounds \< ROUNDS; (\*rounds)++) {printf("%s: round %u\n", name, \*rounds);/\* Threads of equal priority also take turns on every tick; yielding does it now. \*/pbl\_thread\_yield();}}static void prv\_start(struct pbl\_thread \*t, const char \*name, pbl\_thread\_entry\_t entry, void \*arg,pbl\_prio\_t prio, void \*stack, size\_t stack\_size) {const struct pbl\_thread\_attr attr = {.name = name,.entry = entry,.arg = arg,.prio = prio,.privileged = true,.stack = stack,.stack\_size = stack\_size,};pbl\_thread\_create(t, &attr);}int main(void) {static unsigned int s\_ping\_rounds;static unsigned int s\_pong\_rounds;printf("main: creating a thread of higher priority\n");prv\_start(&s\_urgent, "urgent", prv\_urgent, NULL, URGENT\_PRIO, s\_urgent\_stack,sizeof(s\_urgent\_stack));printf("main: urgent has %s\n",pbl\_thread\_state(&s\_urgent) == PBL\_THREAD\_DEAD ? "ended" : "not ended");prv\_start(&s\_ping, "ping", prv\_peer, &s\_ping\_rounds, PEER\_PRIO, s\_ping\_stack,sizeof(s\_ping\_stack));prv\_start(&s\_pong, "pong", prv\_peer, &s\_pong\_rounds, PEER\_PRIO, s\_pong\_stack,sizeof(s\_pong\_stack));printf("main: created two threads of lower priority, which wait for main to block\n");while (pbl\_thread\_state(&s\_ping) != PBL\_THREAD\_DEAD ||pbl\_thread\_state(&s\_pong) != PBL\_THREAD\_DEAD) {pbl\_thread\_sleep(PBL\_MSEC(10));}printf("main: ping ran %u rounds, pong ran %u rounds\n", s\_ping\_rounds, s\_pong\_rounds);printf("Sample done\n");return 0;}
```

## Output

```
main: creating a thread of higher priority
urgent: preempted main, which is still inside pbl_thread_create\(\)
main: urgent has ended
main: created two threads of lower priority, which wait for main to block
main: ping ran 3 rounds, pong ran 3 rounds
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/threads.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/threads.md).


---


---

# Kernel: Time

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/time/

This sample measures a sleep with the uptime, sets the wall clock and reads it back a second later, and waits for a condition with `PBL_POLL_SLEEP_MS()`, once for one that comes true and once for one that never does.

The uptime never jumps, so it is what durations and timeouts are measured with; the wall clock is for telling the time.

Run:

`pbl samples samples/kernel/time`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<inttypes.h\>#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/time.h\>/\* 2026-01-01 00:00:00 UTC \*/#define NEW\_YEAR 1767225600static bool prv\_device\_ready(void) {static unsigned int s\_polls;return ++s\_polls \>= 3;}int main(void) {uint64\_t start\_ms;int ret;/\* Uptime only moves forward: use it to measure and to time out. \*/start\_ms = pbl\_uptime\_ms();pbl\_sleep\_ms(50);printf("time: slept 50 ms, uptime moved by at least 50 ms: %s\n",pbl\_uptime\_ms() - start\_ms \>= 50 ? "yes" : "no");/\* The wall clock follows the uptime, and jumps when it is set. \*/pbl\_realtime\_set(NEW\_YEAR);pbl\_sleep\_ms(1000);printf("time: one second after it was set, the wall clock moved by %" PRId32 " s\n",(int32\_t)(pbl\_realtime() - NEW\_YEAR));/\* Waiting for a condition, with the time limit every such wait needs. \*/ret = PBL\_POLL\_SLEEP\_MS(prv\_device\_ready(), 5, 100);printf("time: device ready: %s\n", ret == 0 ? "yes" : "no");ret = PBL\_POLL\_SLEEP\_MS(false, 5, 20);printf("time: a condition that never holds returns %s\n",ret == -ETIMEDOUT ? "-ETIMEDOUT" : "something else");printf("Sample done\n");return 0;}
```

## Output

```
time: slept 50 ms, uptime moved by at least 50 ms: yes
time: one second after it was set, the wall clock moved by \d s
time: device ready: yes
time: a condition that never holds returns -ETIMEDOUT
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/time.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/time.md).


---


---

# Kernel: Work queues

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/work/

This sample defers work to a [work queue](https://developer.repebble.com/pebbleos/docs/kernel/work.md): first to the system’s, then to one it creates. The work item is part of the object it acts on, a pretend sensor, and its function handles every event since its last run.

Three submits made one run: an item is queued at most once, which is why the function drains a count instead of assuming one run per event. The canceled item never ran, so its event stays pending for the next submit.

Run:

`pbl samples samples/kernel/work`

Boards:

every board

## Sources

src/main.c

```
#include \<stdio.h\>#include \<pbl/kernel/thread.h\>#include \<pbl/kernel/work.h\>#include \<pbl/util/misc.h\>/\* A work item lives in the object it acts on, which its function gets back. \*/struct sensor {const char \*name;unsigned int pending\_events;unsigned int runs;struct pbl\_work work;};static void prv\_sensor\_work(struct pbl\_work \*work) {struct sensor \*sensor = PBL\_CONTAINER\_OF(work, struct sensor, work);/\* One run serves every event since the last one, however often it was submitted. \*/printf("%s: handling %u events on %s\n", sensor-\>name, sensor-\>pending\_events,pbl\_thread\_name(pbl\_thread\_current()));sensor-\>pending\_events = 0;sensor-\>runs++;}static void prv\_sensor\_event(struct pbl\_workq \*q, struct sensor \*sensor) {sensor-\>pending\_events++;if (!pbl\_work\_submit(q, &sensor-\>work)) {printf("%s: already pending, not queued again\n", sensor-\>name);}}static struct sensor s\_accel = {.name = "accel", .work = PBL\_WORK\_INITIALIZER(prv\_sensor\_work)};static struct sensor s\_touch = {.name = "touch", .work = PBL\_WORK\_INITIALIZER(prv\_sensor\_work)};/\* A queue of its own keeps slow work from delaying the system's. \*/static PBL\_WORKQ\_DEFINE(s\_sensor\_q);PBL\_THREAD\_STACK\_DEFINE(s\_sensor\_q\_stack, 1024);static struct pbl\_thread s\_sensor\_q\_thread;int main(void) {const struct pbl\_thread\_attr attr = {.name = "sensor\_q",.entry = pbl\_workq\_thread,.arg = &s\_sensor\_q,.prio = CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO - 1,.privileged = true,.stack = s\_sensor\_q\_stack,.stack\_size = sizeof(s\_sensor\_q\_stack),};/\* Both queues run below main, so nothing runs until main waits for them. \*/printf("main: three accel events for the system queue\n");for (unsigned int i = 0; i \< 3; i++) {prv\_sensor\_event(&pbl\_sys\_workq, &s\_accel);}pbl\_workq\_flush(&pbl\_sys\_workq);printf("main: accel work ran %u time(s)\n", s\_accel.runs);printf("main: touch and accel events for a queue of our own\n");pbl\_thread\_create(&s\_sensor\_q\_thread, &attr);prv\_sensor\_event(&s\_sensor\_q, &s\_touch);prv\_sensor\_event(&s\_sensor\_q, &s\_accel);pbl\_workq\_flush(&s\_sensor\_q);printf("main: a touch event, canceled before the queue gets to it\n");prv\_sensor\_event(&s\_sensor\_q, &s\_touch);if (pbl\_work\_cancel\_sync(&s\_touch.work)) {printf("main: touch work was pending and will not run\n");}pbl\_workq\_flush(&s\_sensor\_q);printf("main: touch work ran %u time(s)\n", s\_touch.runs);printf("Sample done\n");return 0;}
```

## Output

```
accel: already pending, not queued again
accel: already pending, not queued again
accel: handling 3 events on SysWorkq
main: accel work ran 1 time\(s\)
touch: handling 1 events on sensor_q
accel: handling 1 events on sensor_q
main: touch work was pending and will not run
main: touch work ran 1 time\(s\)
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/work.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/work.md).


---


---

# USB: Firmware upgrade

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/dfu/

This sample is a USB device in DFU mode: `dfu-util` downloads an image to a 1 MiB flash partition, labelled `dfu` in the sample’s board overlay, and uploads it back. The flash is erased and written by a work item while the host polls the device, not from the controller’s interrupt.

Connect the board’s USB device port to a computer, then:

```
dfu-util -l
head -c 300000 /dev/urandom > image.bin
dfu-util -d 1209:0001 -a 0 -D image.bin
dfu-util -d 1209:0001 -a 0 -U readback.bin -Z 300000cmp image.bin readback.bin
```

Run:

`pbl samples samples/subsys/usb/dfu`

Boards:

every board

## Sources

src/main.c

```
#include \<stdio.h\>#include \<pbl/board/partitions.h\>#include \<pbl/usb/dfu.h\>#include \<pbl/usb/usbd.h\>/\* The partition the host downloads to, from the board overlay of the sample. \*/PBL\_USB\_DFU\_REGION\_DEFINE(image, PART\_DFU);int main(void) {int ret;ret = pbl\_usbd\_enable();if (ret != 0) {fprintf(stderr, "dfu: USB failed (%d)\n", ret);return ret;}/\* The device now serves the host from the controller's interrupt and the system work queue. \*/printf("dfu: ready, partition of %d KiB at 0x%x\n", (int)(PART\_DFU\_SIZE / 1024U),(unsigned int)PART\_DFU\_OFFSET);return 0;}
```

## Output

```
dfu: ready, partition of \d+ KiB at 0x[0-9a-f]+
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/usb/dfu.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/usb/dfu.md).


---


---

# USB: Loopback with alternate settings

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/loopback/

This sample defines a USB function of its own, a vendor-specific interface with three alternate settings: setting 0 has no endpoints, setting 1 loops data back on a pair of bulk endpoints, and setting 2 on the same endpoint addresses as interrupt ones. Each setting names itself with a string of the function, which the stack numbers for the device. When the host selects a setting, the stack switches the endpoints and calls the function’s `set_alt()`, which starts reading; what arrives is sent back.

Connect the board’s USB device port to a computer, and select a setting and exchange data with a USB library, as pyusb:

```
import usb.coredev=usb.core.find(idVendor=0x1209,idProduct=0x0001)dev.set\_interface\_altsetting(interface=0,alternate\_setting=1)ep\_out,ep\_in=dev.get\_active\_configuration()[(0,1)]ep\_out.write(b"hello")print(bytes(ep\_in.read(64)))
```

The stack picks the endpoints of the device, so the script takes them from the descriptors of the setting.

Run:

`pbl samples samples/subsys/usb/loopback`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdatomic.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/drivers/udc.h\>#include \<pbl/kernel/compiler.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/kernel/time.h\>#include \<pbl/usb/usbd.h\>#include \<pbl/util/byteorder.h\>#include \<pbl/util/size.h\>#define RUN\_S 60#define IFACE 0U#define EP\_OUT 0x01U#define EP\_IN (PBL\_UDC\_EP\_IN | 1U)#define ALT\_OFF 0U#define ALT\_BULK 1U#define ALT\_INT 2U#define INT\_MPS 16U#define VENDOR\_CLASS 0xffU#define STRING\_OFF 1U#define STRING\_BULK 2U#define STRING\_INT 3Ustatic const struct PBL\_PACKED {/\* Setting 0, without endpoints \*/struct pbl\_usb\_desc\_iface off;/\* Setting 1, looping back on bulk endpoints \*/struct pbl\_usb\_desc\_iface bulk;struct pbl\_usb\_desc\_ep bulk\_out;struct pbl\_usb\_desc\_ep bulk\_in;/\* Setting 2, on the same endpoints as interrupt ones \*/struct pbl\_usb\_desc\_iface intr;struct pbl\_usb\_desc\_ep intr\_out;struct pbl\_usb\_desc\_ep intr\_in;} s\_desc = {.off ={.bLength = sizeof(struct pbl\_usb\_desc\_iface),.bDescriptorType = PBL\_USB\_DESC\_INTERFACE,.bInterfaceNumber = IFACE,.bAlternateSetting = ALT\_OFF,.bNumEndpoints = 0U,.bInterfaceClass = VENDOR\_CLASS,.iInterface = STRING\_OFF,},.bulk ={.bLength = sizeof(struct pbl\_usb\_desc\_iface),.bDescriptorType = PBL\_USB\_DESC\_INTERFACE,.bInterfaceNumber = IFACE,.bAlternateSetting = ALT\_BULK,.bNumEndpoints = 2U,.bInterfaceClass = VENDOR\_CLASS,.iInterface = STRING\_BULK,},.bulk\_out ={.bLength = sizeof(struct pbl\_usb\_desc\_ep),.bDescriptorType = PBL\_USB\_DESC\_ENDPOINT,.bEndpointAddress = EP\_OUT,.bmAttributes = PBL\_UDC\_EP\_BULK,.wMaxPacketSize = PBL\_CPU\_TO\_LE16(64U),},.bulk\_in ={.bLength = sizeof(struct pbl\_usb\_desc\_ep),.bDescriptorType = PBL\_USB\_DESC\_ENDPOINT,.bEndpointAddress = EP\_IN,.bmAttributes = PBL\_UDC\_EP\_BULK,.wMaxPacketSize = PBL\_CPU\_TO\_LE16(64U),},.intr ={.bLength = sizeof(struct pbl\_usb\_desc\_iface),.bDescriptorType = PBL\_USB\_DESC\_INTERFACE,.bInterfaceNumber = IFACE,.bAlternateSetting = ALT\_INT,.bNumEndpoints = 2U,.bInterfaceClass = VENDOR\_CLASS,.iInterface = STRING\_INT,},.intr\_out ={.bLength = sizeof(struct pbl\_usb\_desc\_ep),.bDescriptorType = PBL\_USB\_DESC\_ENDPOINT,.bEndpointAddress = EP\_OUT,.bmAttributes = PBL\_UDC\_EP\_INTERRUPT,.wMaxPacketSize = PBL\_CPU\_TO\_LE16(INT\_MPS),.bInterval = 1U,},.intr\_in = {.bLength = sizeof(struct pbl\_usb\_desc\_ep),.bDescriptorType = PBL\_USB\_DESC\_ENDPOINT,.bEndpointAddress = EP\_IN,.bmAttributes = PBL\_UDC\_EP\_INTERRUPT,.wMaxPacketSize = PBL\_CPU\_TO\_LE16(INT\_MPS),.bInterval = 1U,},};static const char \*const s\_strings[] = {"Loopback off","Loopback bulk","Loopback interrupt",};/\* The stack's callbacks run in the controller's interrupt: they queue, the main thread prints. \*/static PBL\_MSGQ\_DEFINE(s\_alts, sizeof(uint8\_t), 8);PBL\_USBD\_FUNCTION\_DECLARE(loopback);static uint8\_t s\_alt;static uint8\_t s\_buf[512] PBL\_ALIGNED(PBL\_UDC\_BUF\_ALIGN);static atomic\_uint s\_looped;static uint16\_t prv\_mps(void) {return s\_alt == ALT\_BULK ? pbl\_usbd\_bulk\_mps() : INT\_MPS;}static void prv\_rx\_start(void) {(void)pbl\_udc\_ep\_queue(UDC, pbl\_usbd\_ep(PBL\_USBD\_FUNCTION(loopback), EP\_OUT), s\_buf, prv\_mps());}static void prv\_set\_alt(uint8\_t iface, uint8\_t alt) {s\_alt = alt;if (alt != ALT\_OFF) {prv\_rx\_start();}(void)pbl\_msgq\_put(&s\_alts, &alt, PBL\_NO\_WAIT);}static void prv\_configured(bool on) {s\_alt = ALT\_OFF;}/\* What arrives goes back, then the next packet is read. \*/static void prv\_xfer\_done(uint8\_t ep, int ret) {if (ret \< 0) {return;}if (ep == EP\_OUT) {atomic\_fetch\_add(&s\_looped, (unsigned int)ret);(void)pbl\_udc\_ep\_queue(UDC, pbl\_usbd\_ep(PBL\_USBD\_FUNCTION(loopback), EP\_IN), s\_buf,(size\_t)ret);} else {prv\_rx\_start();}}PBL\_USBD\_FUNCTION\_DEFINE(loopback) = {.desc = &s\_desc,.desc\_len = sizeof(s\_desc),.strings = s\_strings,.num\_strings = PBL\_ARRAY\_SIZE(s\_strings),.configured = prv\_configured,.set\_alt = prv\_set\_alt,.xfer\_done = prv\_xfer\_done,};int main(void) {uint64\_t end = pbl\_uptime\_ms() + RUN\_S \* 1000U;uint8\_t alt;int ret;ret = pbl\_usbd\_enable();if (ret != 0) {fprintf(stderr, "usb: device failed (%d)\n", ret);return ret;}printf("usb: loopback up for %d s\n", RUN\_S);while (pbl\_uptime\_ms() \< end) {if (pbl\_msgq\_get(&s\_alts, &alt, PBL\_MSEC(100)) == 0) {printf("usb: alternate setting %u, %s\n", alt, s\_strings[alt]);}}printf("usb: looped %u bytes\n", atomic\_load(&s\_looped));printf("Sample done\n");return 0;}
```

## Output

```
usb: loopback up
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/usb/loopback.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/usb/loopback.md).


---


---

# USB: Serial port echo

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/cdc_acm/

This sample is a serial port over USB that sends back what the host sends, for a minute. The receive callback of the port runs in the controller’s interrupt, so it only queues the bytes, and the main thread echoes them.

Connect the board’s USB device port to a computer, which then has a new serial port, as `/dev/cu.usbmodem*` on macOS or `/dev/ttyACM*` on Linux, and type into it. The port has no flow control: bursts larger than the sample’s queue lose bytes.

Run:

`pbl samples samples/subsys/usb/cdc_acm`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/kernel/time.h\>#include \<pbl/usb/cdc\_acm.h\>#define ECHO\_S 60#define QUEUE\_LEN 2048/\* The receive callback runs in the controller's interrupt: it queues, the main thread echoes. \*/static PBL\_MSGQ\_DEFINE(s\_rx, sizeof(uint8\_t), QUEUE\_LEN);static void prv\_rx(const struct pbl\_uart \*uart, uint8\_t c, void \*arg) {(void)pbl\_msgq\_put(&s\_rx, &c, PBL\_NO\_WAIT);}int main(void) {uint64\_t end = pbl\_uptime\_ms() + ECHO\_S \* 1000U;unsigned int count = 0U;uint8\_t c;int ret;/\* The device connects to the bus as the port comes up, with the other devices. \*/ret = pbl\_uart\_rx\_enable(USB\_CDC\_ACM\_UART(0), prv\_rx, nullptr);if (ret != 0) {fprintf(stderr, "usb: serial port failed (%d)\n", ret);return ret;}printf("usb: serial port up, echoing for %d s\n", ECHO\_S);while (pbl\_uptime\_ms() \< end) {if (pbl\_msgq\_get(&s\_rx, &c, PBL\_MSEC(100)) != 0) {continue;}pbl\_uart\_poll\_out(USB\_CDC\_ACM\_UART(0), c);count++;}printf("usb: echoed %u bytes\n", count);printf("Sample done\n");return 0;}
```

## Output

```
usb: serial port up
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/usb/cdc\_acm.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/usb/cdc_acm.md).


---


---

# USB: Test function

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/test/

This sample runs the USB test function (`CONFIG_USB_TEST`) and nothing else, for the integration tests in `tests/integration/usb`, which drive it from the host the board’s USB device port is connected to. See [USB](https://developer.repebble.com/pebbleos/docs/subsystems/usb.md) for what the function does, and [Integration tests](https://developer.repebble.com/pebbleos/docs/development/tests/integration.md) for running the tests.

Run:

`pbl samples samples/subsys/usb/test`

Boards:

every board

## Sources

src/main.c

```
#include \<stdio.h\>#include \<pbl/usb/usbd.h\>int main(void) {int ret;ret = pbl\_usbd\_enable();if (ret != 0) {fprintf(stderr, "usb: test function failed (%d)\n", ret);return ret;}printf("usb: test function up\n");return 0;}
```

## Output

```
usb: test function up
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/usb/test.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/usb/test.md).


---


---

# USB: Two serial ports

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/cdc_acm_dual/

This sample has two serial ports over USB: the console on the first, given to it by the sample’s `roles.yml`, and an echo of what the host sends on the second, for two minutes. Every 10 s the console tells whether the second port is open.

Connect the board’s USB device port to a computer, which then has two new serial ports, as `/dev/cu.usbmodem*` on macOS or `/dev/ttyACM*` on Linux. The console keeps what it prints until a terminal opens the first port, the boot banner included, and then sends it.

Run:

`pbl samples samples/subsys/usb/cdc_acm_dual`

Boards:

every board

## Sources

roles.yml

```
console\_uart:symbol: USB\_CDC\_ACM\_UART(0)include: pbl/usb/cdc\_acm.h
```

src/main.c

```
#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/kernel/time.h\>#include \<pbl/usb/cdc\_acm.h\>#define RUN\_S 120#define TICK\_S 10#define QUEUE\_LEN 2048/\* The receive callback runs in the controller's interrupt: it queues, the main thread echoes. \*/static PBL\_MSGQ\_DEFINE(s\_rx, sizeof(uint8\_t), QUEUE\_LEN);static void prv\_rx(const struct pbl\_uart \*uart, uint8\_t c, void \*arg) {(void)pbl\_msgq\_put(&s\_rx, &c, PBL\_NO\_WAIT);}int main(void) {uint64\_t start = pbl\_uptime\_ms();uint64\_t tick = start;unsigned int count = 0U;uint8\_t c;int ret;ret = pbl\_uart\_rx\_enable(USB\_CDC\_ACM\_UART(1), prv\_rx, nullptr);if (ret != 0) {printf("usb: serial port 1 failed (%d)\n", ret);return ret;}printf("usb: console on port 0, echo on port 1 for %d s\n", RUN\_S);while (pbl\_uptime\_ms() - start \< RUN\_S \* 1000U) {if (pbl\_uptime\_ms() \>= tick) {printf("usb: %u s, port 1 %s, %u bytes echoed\n", (unsigned int)((tick - start) / 1000U),pbl\_usb\_cdc\_acm\_dtr(USB\_CDC\_ACM\_UART(1)) ? "open" : "closed", count);tick += TICK\_S \* 1000U;}if (pbl\_msgq\_get(&s\_rx, &c, PBL\_MSEC(100)) != 0) {continue;}pbl\_uart\_poll\_out(USB\_CDC\_ACM\_UART(1), c);count++;}printf("usb: echoed %u bytes\n", count);printf("Sample done\n");return 0;}
```

## Output

```
usb: console on port 0, echo on port 1
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/usb/cdc\_acm\_dual.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/usb/cdc_acm_dual.md).


---


---

# USB: Vendor interface echo

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/webusb/

This sample is a vendor interface over USB, with a bulk endpoint in each direction, that sends back each transfer the host sends, for a minute. A transfer ends with a short packet or at 512 bytes.

The interface gives a device interface GUID, so Windows binds it to WinUSB from the Microsoft OS 2.0 descriptors, and the device has the WebUSB platform capability, with a landing page. Other hosts reach it through libusb, as with pyusb:

```
import usb.coredev=usb.core.find(idVendor=0x1209,idProduct=0x0001)ep\_out,ep\_in=dev.get\_active\_configuration()[(0,0)]ep\_out.write(b"hello")print(bytes(ep\_in.read(512)))
```

The stack picks the endpoints of the device, so the script takes them from the descriptors of the interface.

Run:

`pbl samples samples/subsys/usb/webusb`

Boards:

every board

## Sources

src/main.c

```
#include \<stdatomic.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/drivers/udc.h\>#include \<pbl/kernel/compiler.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/usb/usbd.h\>#include \<pbl/util/byteorder.h\>#define ECHO\_S 60#define BUF\_LEN 512U#define IFACE 0U#define EP\_OUT 1U#define EP\_IN (PBL\_UDC\_EP\_IN | 1U)#define VENDOR\_CLASS 0xffUstatic const struct PBL\_PACKED {struct pbl\_usb\_desc\_iface iface;struct pbl\_usb\_desc\_ep out;struct pbl\_usb\_desc\_ep in;} s\_desc = {.iface ={.bLength = sizeof(struct pbl\_usb\_desc\_iface),.bDescriptorType = PBL\_USB\_DESC\_INTERFACE,.bInterfaceNumber = IFACE,.bNumEndpoints = 2U,.bInterfaceClass = VENDOR\_CLASS,},.out ={.bLength = sizeof(struct pbl\_usb\_desc\_ep),.bDescriptorType = PBL\_USB\_DESC\_ENDPOINT,.bEndpointAddress = EP\_OUT,.bmAttributes = PBL\_UDC\_EP\_BULK,.wMaxPacketSize = PBL\_CPU\_TO\_LE16(64U),},.in = {.bLength = sizeof(struct pbl\_usb\_desc\_ep),.bDescriptorType = PBL\_USB\_DESC\_ENDPOINT,.bEndpointAddress = EP\_IN,.bmAttributes = PBL\_UDC\_EP\_BULK,.wMaxPacketSize = PBL\_CPU\_TO\_LE16(64U),},};PBL\_USBD\_FUNCTION\_DECLARE(webusb);static atomic\_bool s\_configured;static atomic\_uint s\_count;static uint8\_t s\_buf[BUF\_LEN] PBL\_ALIGNED(PBL\_UDC\_BUF\_ALIGN);static uint8\_t prv\_ep(uint8\_t ep) {return pbl\_usbd\_ep(PBL\_USBD\_FUNCTION(webusb), ep);}/\* A transfer ends with a short packet or a full buffer, and goes back as it came. \*/static void prv\_rx\_start(void) {(void)pbl\_udc\_ep\_queue(UDC, prv\_ep(EP\_OUT), s\_buf, sizeof(s\_buf));}static void prv\_configured(bool on) {atomic\_store(&s\_configured, on);if (on) {prv\_rx\_start();}}static void prv\_xfer\_done(uint8\_t ep, int ret) {if (ret \< 0 || !atomic\_load(&s\_configured)) {return;}if (ep == EP\_OUT && ret \> 0) {atomic\_fetch\_add(&s\_count, (unsigned int)ret);(void)pbl\_udc\_ep\_queue(UDC, prv\_ep(EP\_IN), s\_buf, (size\_t)ret);return;}prv\_rx\_start();}PBL\_USBD\_FUNCTION\_DEFINE(webusb) = {.desc = &s\_desc,.desc\_len = sizeof(s\_desc),.configured = prv\_configured,.xfer\_done = prv\_xfer\_done,.winusb\_guid = "{DE07B10A-24B5-440C-A638-F3855BEB7979}",};int main(void) {int ret;ret = pbl\_usbd\_enable();if (ret != 0) {fprintf(stderr, "usb: device failed (%d)\n", ret);return ret;}printf("usb: vendor interface up, echoing for %d s\n", ECHO\_S);pbl\_sleep\_ms(ECHO\_S \* 1000U);printf("usb: echoed %u bytes\n", atomic\_load(&s\_count));printf("Sample done\n");return 0;}
```

## Output

```
usb: vendor interface up
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/usb/webusb.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/usb/webusb.md).


---

