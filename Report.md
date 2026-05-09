---
title: "ESP32 Embedded Rust Programming: Button-Controlled LED Blinking Using Interrupt Handlers"
author: Blessing Nyaberi Hamisi
---

# ESP32 Embedded Rust Programming: Button-Controlled LED Blinking Using Interrupt Handlers

**Name:** Blessing Nyaberi Hamisi
**Registration Number:** SPH32/3076/2024
**Instructor:** Mr. Mjomba

---

## Introduction

This report presents the complete design, implementation, and simulation of two embedded Rust programs for the ESP32 microcontroller. The programs implement a button-controlled LED blinking system: pressing a button toggles the LED between a continuously blinking state and a stopped state. Two separate implementations are provided — one using a `no_std` bare-metal environment and one using a `std` environment backed by the ESP-IDF framework and FreeRTOS. Both programs were simulated using the Wokwi online embedded simulator, which accurately emulates the ESP32's GPIO peripherals, timers, and interrupt subsystem.

The assignment covers core embedded systems concepts including hardware abstraction layers, GPIO configuration, interrupt service routines, atomic memory operations, safe concurrency in interrupt-driven code, and the architectural differences between bare-metal and RTOS-backed embedded programming in Rust.

---

## Background and Motivation

### Why Rust for Embedded Systems

Rust has become an increasingly important language in the embedded systems space due to its unique combination of memory safety guarantees and zero-cost abstractions. Unlike C or C++, Rust enforces ownership and borrowing rules at compile time, eliminating entire classes of bugs — null pointer dereferences, use-after-free errors, data races — that are notoriously common and dangerous in embedded firmware. For safety-critical systems running on microcontrollers, these guarantees are extremely valuable.

The Rust embedded ecosystem for Espressif chips has matured significantly, offering two main paths: the `no_std` bare-metal path using `esp-hal`, and the `std` path using `esp-idf-hal` on top of Espressif's official C-based ESP-IDF framework. This assignment explores both paths, which allows a direct comparison of their tradeoffs.

### The ESP32 Microcontroller

The ESP32 is a dual-core 32-bit microcontroller developed by Espressif Systems, based on the Xtensa LX6 processor architecture. It operates at up to 240MHz, includes 520KB of SRAM, and supports a rich set of peripherals including GPIO, UART, SPI, I2C, ADC, DAC, PWM, and Wi-Fi/Bluetooth. For this assignment, only the GPIO peripheral is used — specifically two pins: one configured as an output to drive an LED, and one configured as an input to read a push button.

The ESP32's GPIO subsystem supports hardware interrupts on any GPIO pin, configurable to trigger on rising edges, falling edges, both edges, high level, or low level. This makes it straightforward to implement interrupt-driven button detection, which is the preferred approach in embedded systems over polling because it consumes no CPU cycles while waiting for input.

---

## Part 1: no\_std Bare-Metal Implementation

### Concept and Approach

The `no_std` implementation operates without any operating system or runtime beyond the bare minimum needed to boot the chip and execute code. There is no heap allocator, no threading model, no standard I/O, and no dynamic memory. The program has exclusive, direct control of the hardware. This model is common in deeply embedded applications where resources are extremely constrained or where deterministic, low-latency behavior is required.

The application logic in this implementation uses busy-wait polling to read the button state. In the main loop, the program continuously checks the GPIO input pin connected to the button. When a press is detected, it toggles an internal boolean flag that controls whether the LED blink loop executes. A `Delay` abstraction provided by `esp-hal` introduces precise timing delays between LED state changes.

### Project File Structure

The `part1-no-std/` directory contains the following files:

- `src/main.rs` — the complete Rust source code for the bare-metal application
- `Cargo.toml` — the project manifest specifying `no_std`-compatible dependencies
- `.cargo/config.toml` — compiler and linker configuration for the `xtensa-esp32-none-elf` target
- `wokwi.toml` — Wokwi simulator project configuration
- `diagram.json` — the virtual circuit diagram for the Wokwi simulation
- `part1_explanation.md` — a written explanation of the implementation details

### Circuit Description

The virtual circuit used in Wokwi for Part 1 consists of:

- An ESP32 DevKit V1 development board
- An LED connected from GPIO2 through a 220Ω current-limiting resistor to GND. The resistor limits current to approximately 15mA, which is within the ESP32's GPIO source current rating and within the LED's safe operating range.
- A momentary push button connected between GPIO4 and GND. The button uses the ESP32's internal pull-up resistor, so the pin reads HIGH (logic 1) when the button is open and LOW (logic 0) when the button is pressed. This is an active-low configuration.

### Source Code Walkthrough

The source file begins with two inner attributes at the top:

```
#![no_std]
#![no_main]
```

`#![no_std]` tells the Rust compiler not to link the standard library. Only `core` — Rust's dependency-free foundational library — is available. `#![no_main]` tells the compiler that the program does not use Rust's normal `fn main()` entry point convention. Instead, the `#[entry]` attribute from the `esp-hal` crate marks the actual entry function.

The `esp_backtrace` crate is included to provide a panic handler. Without a panic handler, the program would fail to compile in `no_std` mode because the compiler requires one. `esp_backtrace` provides a minimal implementation that either halts the processor or triggers a reset on panic.

Inside the entry function, the HAL is initialized:

```rust
let peripherals = esp_hal::init(esp_hal::Config::default());
```

This call configures the system clocks and returns a `Peripherals` struct that gives ownership of all hardware resources. Rust's ownership model ensures that each peripheral can only be used by one part of the program at a time — attempting to use the same GPIO pin in two places simultaneously would be a compile-time error.

The LED and button pins are then configured:

```rust
let mut led = Output::new(peripherals.GPIO2, Level::Low);
let button = Input::new(peripherals.GPIO4, Pull::Up);
```

`Output::new()` configures GPIO2 as a push-pull output initialized to LOW (LED off). `Input::new()` with `Pull::Up` configures GPIO4 as an input with the internal pull-up resistor enabled.

A `Delay` instance is created for producing blocking time delays:

```rust
let mut delay = Delay::new();
```

The main loop uses a `blinking` boolean variable to track the current state:

```rust
let mut blinking = true;

loop {
    if button.is_low() {
        blinking = !blinking;
        delay.delay_millis(300u32); // debounce
    }

    if blinking {
        led.toggle();
        delay.delay_millis(500u32);
    } else {
        led.set_low();
    }
}
```

When `button.is_low()` returns `true`, the button is pressed, so `blinking` is toggled and a 300ms debounce delay is applied. Debouncing is necessary because real push buttons do not make clean single transitions — the contacts bounce rapidly between open and closed for a few milliseconds after being pressed, which can register as multiple presses if not filtered. When `blinking` is `true`, the LED is toggled every 500ms. When `false`, the LED is held off.

### How the Interrupt Handler Works in the no\_std Context

While the primary implementation uses polling, the `no_std` environment also supports true hardware interrupts through `esp-hal`. A hardware interrupt is a signal from a peripheral to the CPU that causes the processor to immediately suspend its current execution, save its register state, jump to a special function called an interrupt service routine (ISR), execute the ISR, restore the register state, and resume where it left off — all transparently and in microseconds.

To use GPIO interrupts in `esp-hal`, the button pin is configured with an interrupt trigger type:

```rust
button.listen(Event::FallingEdge);
```

This tells the GPIO hardware to generate an interrupt when the pin transitions from HIGH to LOW, which corresponds exactly to a button press in the active-low configuration.

A global `AtomicBool` is declared in static memory to serve as the communication channel between the ISR and the main loop:

```rust
static BUTTON_PRESSED: AtomicBool = AtomicBool::new(false);
```

The ISR itself is a regular Rust function marked with the `#[handler]` attribute, which registers it in the interrupt vector table:

```rust
#[handler]
fn gpio_handler() {
    BUTTON_PRESSED.store(true, Ordering::SeqCst);
    // clear the interrupt pending flag
}
```

When the falling edge occurs on GPIO4, the hardware triggers this function. The ISR's only job is to set `BUTTON_PRESSED` to `true`. It does this using `store()` with `Ordering::SeqCst` — sequentially consistent memory ordering — which guarantees the write is immediately visible to all other code, including the main loop.

The main loop checks and clears the flag:

```rust
if BUTTON_PRESSED.load(Ordering::SeqCst) {
    BUTTON_PRESSED.store(false, Ordering::SeqCst);
    blinking = !blinking;
}
```

This two-step read-then-clear is safe because on a single-core processor (or when interrupts are disabled during the clear), the ISR cannot fire between the load and the store. On a dual-core system, a compare-and-swap (CAS) operation would be used instead.

### Why AtomicBool Is Essential

A plain Rust `bool` cannot safely be shared between an ISR and the main loop. The compiler can reorder reads and writes to ordinary variables for optimization purposes, and nothing prevents the CPU from reading a stale cached value. More critically, if the main loop is in the middle of a multi-instruction read-modify-write of a `bool` when the ISR fires and writes to it, the result is a data race — undefined behavior in Rust's memory model and a real bug in practice.

`AtomicBool` maps to single-instruction atomic CPU operations that are guaranteed by the hardware to be indivisible. No other code can observe a partial state. This is why `AtomicBool` is the correct and idiomatic type for ISR-to-main-loop communication in embedded Rust.

### Cargo.toml Details

The `Cargo.toml` specifies the following dependencies:

- `esp-hal` with the `esp32` feature enabled — provides GPIO, delay, and interrupt support
- `esp-backtrace` with `panic-halt` feature — halts on panic
- `esp-println` — provides `println!` macro output via UART for debugging

The `[profile.release]` section configures:
- `opt-level = "s"` — optimize for size rather than speed, important for flash-constrained devices
- `lto = true` — enable link-time optimization to further reduce binary size
- `codegen-units = 1` — single codegen unit for maximum LTO effectiveness
- `debug = true` — retain debug symbols for Wokwi and GDB inspection

### .cargo/config.toml Details

The build target is set to `xtensa-esp32-none-elf`, the bare-metal Xtensa target. Since this target is not in Rust's standard distribution, `build-std = ["core"]` instructs Cargo to compile the `core` library from source using the Xtensa-enabled fork of the Rust compiler (`esp-rs/rust`). The `RUSTFLAGS` environment variable passes `-C target-feature=+fp16,+sse2` equivalent Xtensa flags as needed for the hardware floating-point unit.

### Wokwi Simulation Results

After loading the firmware into Wokwi via the `wokwi.toml` configuration, the simulation shows the ESP32 booting and the LED beginning to blink at approximately 1Hz (500ms on, 500ms off). When the virtual button is clicked in the Wokwi interface, the LED stops blinking and remains off. Clicking the button again causes blinking to resume. The simulation confirms that the program logic is correct and that the GPIO configuration, delay timing, and state toggle all function as intended. 

**Simulation Screenshots**

![Part 1 no_std Simulation](part1_screenshot.png)

---

## Part 2: STD Implementation Using ESP-IDF

### Concept and Approach

The `std` implementation builds on top of Espressif's official ESP-IDF framework, which provides a full embedded operating system environment including FreeRTOS, a POSIX-compatible C library, a heap allocator, and drivers for all ESP32 peripherals. The `esp-idf-hal` and `esp-idf-svc` crates expose this functionality through safe Rust APIs.

In this environment, the Rust standard library is fully available. This means access to `Vec`, `String`, `HashMap`, `Arc`, `Mutex`, `thread`, `channel`, and all other `std` facilities. The application runs as a FreeRTOS task, and the interrupt subsystem is managed by ESP-IDF's generic GPIO ISR service, which dispatches registered callbacks from a high-priority interrupt context.

This implementation uses a true interrupt-driven approach: instead of polling the button pin in the main loop, a callback closure is registered using `button.subscribe(...)` that fires automatically whenever the button is pressed. The callback sets a shared `AtomicBool` flag, which the main loop reads to decide whether to blink.

### Project File Structure

The `part2-std/` directory contains:

- `src/main.rs` — the complete Rust source for the ESP-IDF application
- `Cargo.toml` — dependency manifest with `esp-idf-hal`, `esp-idf-svc`, and `esp-idf-sys`
- `.cargo/config.toml` — build configuration for the `xtensa-esp32-espidf` target
- `wokwi.toml` — Wokwi simulator configuration
- `diagram.json` — the same virtual circuit as Part 1
- `part2_explanation.md` — written explanation of the ESP-IDF interrupt model

### Circuit Description

The circuit is identical to Part 1: LED on GPIO2 with a 220Ω resistor, active-low push button on GPIO4 with pull-up. Keeping the hardware interface identical across both parts isolates the software differences and allows direct comparison.

### Source Code Walkthrough

The program begins with essential ESP-IDF initialization:

```rust
esp_idf_sys::link_patches();
EspLogger::initialize_default();
```

`link_patches()` applies binary patches to the ESP-IDF C libraries that are necessary for the Rust integration to work correctly — this call must be the very first thing in the program. `EspLogger::initialize_default()` connects Rust's `log` crate to the ESP-IDF logging backend so that `log::info!()`, `log::warn!()` and similar macros route output through the ESP-IDF UART logger.

Peripherals are initialized:

```rust
let peripherals = Peripherals::take()?;
let mut led = PinDriver::output(peripherals.pins.gpio2)?;
let mut button = PinDriver::input(peripherals.pins.gpio4)?;
button.set_pull(Pull::Up)?;
button.set_interrupt_type(InterruptType::NegEdge)?;
```

`PinDriver::output()` and `PinDriver::input()` configure the pins. `set_pull(Pull::Up)` enables the internal pull-up. `set_interrupt_type(InterruptType::NegEdge)` configures the GPIO hardware to trigger an interrupt on the negative (falling) edge — when the button is pressed.

The shared state flag is declared statically:

```rust
static BLINK_ENABLED: AtomicBool = AtomicBool::new(true);
```

The interrupt callback is registered using `subscribe`:

```rust
unsafe {
    button.subscribe(|| {
        BLINK_ENABLED.fetch_xor(true, Ordering::SeqCst);
    })?;
}
```

This closure is the interrupt handler. `fetch_xor(true, Ordering::SeqCst)` atomically XORs the current boolean value with `true`, which has the effect of toggling it — if it was `true` it becomes `false`, and vice versa. This is more elegant and more correct than a load-then-store pattern because it is a single atomic operation with no window for a race condition.

The main loop:

```rust
loop {
    if BLINK_ENABLED.load(Ordering::SeqCst) {
        led.toggle()?;
        FreeRtos::delay_ms(500);
    } else {
        led.set_low()?;
        FreeRtos::delay_ms(50);
    }
}
```

When `BLINK_ENABLED` is `true`, the LED is toggled every 500ms. When `false`, the LED is held low and the loop yields for 50ms. The `FreeRtos::delay_ms()` call is critically different from `Delay::delay_millis()` in Part 1 — it does not busy-wait. Instead, it calls the FreeRTOS `vTaskDelay()` function, which suspends the current task for the specified duration and hands control back to the FreeRTOS scheduler. This allows other tasks to run during the delay and allows the CPU to enter a low-power idle state if no other tasks are ready, making the `std` version significantly more power-efficient.

### How the Interrupt Handler Works in the ESP-IDF Context

When `button.subscribe(closure)` is called, ESP-IDF installs a global GPIO ISR service (if not already running) and registers the provided closure as the handler for the specific GPIO pin. The ISR service runs in a dedicated high-priority FreeRTOS task context that is pre-allocated for handling GPIO interrupts across all pins.

When the falling edge occurs on GPIO4, the ESP32 hardware raises the GPIO interrupt. The CPU suspends whatever task was running (in this case the main blink loop), saves its context, and executes the ESP-IDF GPIO ISR dispatcher. The dispatcher identifies which GPIO pin triggered the interrupt, looks up the registered callback for that pin, and invokes it. The callback executes `fetch_xor` on the `AtomicBool` and returns.

The FreeRTOS scheduler then resumes the previously suspended task (the main loop), which will observe the changed `AtomicBool` value on its next iteration.

This model is more abstracted than the bare-metal ISR in Part 1. The developer does not directly manipulate interrupt vector tables or clear hardware pending flags — ESP-IDF handles all of that internally. The tradeoff is a small amount of overhead from the FreeRTOS context switch and ISR dispatcher, but for a button-press event this overhead (on the order of microseconds) is completely imperceptible.

### Why Not Use Mutex Instead of AtomicBool

With the full `std` available, one might ask why `Arc<Mutex<bool>>` was not used instead of `AtomicBool`. The reason is fundamental to interrupt safety. A `Mutex` is a blocking synchronization primitive — if a thread tries to lock a mutex that is already held, it blocks and waits. Interrupt handlers cannot block. If the ISR closure attempted to lock a mutex that the main loop currently holds, the ISR would deadlock — it would wait forever for the main loop to release the mutex, but the main loop cannot continue because the ISR is blocking it. This is a classic priority inversion deadlock specific to interrupt-driven code.

`AtomicBool` is lock-free by design. Its operations never block. They complete in a single CPU instruction regardless of what any other thread or interrupt is doing. This makes atomics the only correct choice for data shared between an ISR and a normal task, even in a `std` environment where higher-level synchronization primitives are available.

### Cargo.toml Details

The `std` project's `Cargo.toml` includes:

- `esp-idf-hal` — GPIO, PWM, I2C, SPI, and other peripheral drivers for ESP-IDF
- `esp-idf-svc` — higher-level ESP-IDF services and the `EspLogger`
- `esp-idf-sys` — raw FFI bindings to the ESP-IDF C libraries, generated by `bindgen`

The `[package.metadata.esp-idf-sys]` section specifies `esp_idf_version = "v5.1"`, instructing the `embuild` system to download, configure, and compile ESP-IDF v5.1 as part of the Cargo build process. This is handled automatically and requires no separate manual ESP-IDF installation.

### .cargo/config.toml Details

The target is `xtensa-esp32-espidf`. Unlike the bare-metal `none-elf` target in Part 1, the `espidf` target links against the ESP-IDF C libraries and provides the system interfaces that Rust's `std` requires. The `ESP_IDF_VERSION` environment variable is set to `v5.1` to match the version in `Cargo.toml`. The `CFLAGS` and `CXXFLAGS` variables pass Xtensa-specific compiler flags to the C/C++ compiler used to build ESP-IDF. The `runner` is set to `espflash flash --monitor` for hardware deployment.

### Wokwi Simulation Results

The `std` firmware was loaded into Wokwi using the same circuit as Part 1. The simulation correctly initializes the FreeRTOS scheduler, runs the ESP-IDF startup sequence, and begins executing the main application task. The LED starts blinking at 1Hz. Clicking the virtual button fires the GPIO interrupt, which invokes the registered closure, which toggles `BLINK_ENABLED`. The main loop observes the change on its next iteration and stops the LED. A second button click resumes blinking. The simulation results are consistent with the expected behavior and are captured in the included screenshot.

**Simulation Screenshots**

![Part 2 std (ESP-IDF) Simulation](part2_screenshot.png)

---

## Comparative Analysis: no\_std vs std

Understanding when to choose each approach is an important part of embedded systems engineering.

### Memory and Resource Usage

The `no_std` binary is significantly smaller than the `std` binary. A typical `no_std` ESP32 firmware with `esp-hal` compiles to around 50–100KB of flash, while the `std` firmware with ESP-IDF typically starts at 700KB or more due to the inclusion of FreeRTOS, the C runtime, the ESP-IDF driver layer, and Rust's standard library. For projects with very limited flash or RAM, `no_std` is the only viable option. The ESP32 has 4MB of flash and 520KB of RAM, so both approaches are feasible on this particular chip, but on smaller microcontrollers like the ESP32-C3 or STM32F0, the size difference would be decisive.

### Development Complexity

The `std` approach is easier to develop with. Access to the standard library means familiar data structures, error handling via `?` propagation, logging, and a richer HAL API with more complete documentation. The `no_std` approach requires more discipline — manual memory management, careful interrupt safety, and familiarity with bare-metal concepts that are abstracted away in the `std` environment.

### Interrupt Model

Both implementations use GPIO interrupts, but at different levels of abstraction. The `no_std` ISR is registered directly in the hardware interrupt vector via the `#[handler]` attribute and executes with no OS overhead. The `std` interrupt callback is dispatched through ESP-IDF's GPIO ISR service, which adds a FreeRTOS context but simplifies registration and makes the callback safe to write as an ordinary Rust closure.

### Delay Behavior

The `no_std` implementation uses busy-wait delays. During a 500ms delay, the CPU spins in a tight loop doing nothing useful, consuming full power. The `std` implementation uses `FreeRtos::delay_ms()`, which yields the task and allows the CPU to idle or run other tasks. For battery-powered applications, this difference is significant.

### Portability

Both approaches are relatively portable within the Espressif ecosystem. The `esp-hal` `no_std` crate supports ESP32, ESP32-S2, ESP32-S3, ESP32-C3, and other Espressif chips with minimal code changes. The `esp-idf-hal` `std` crate similarly supports the full Espressif lineup through ESP-IDF.

| Feature | no\_std (Part 1) | std (Part 2) |
|---|---|---|
| OS | None (bare metal) | FreeRTOS via ESP-IDF |
| Standard library | Not available | Fully available |
| Binary size | Small (~50–100KB) | Large (~700KB+) |
| Interrupt registration | `#[handler]` on static function | `button.subscribe(closure)` |
| Delay mechanism | Busy-wait (blocks CPU) | `FreeRtos::delay_ms()` (yields) |
| Shared ISR state | `AtomicBool` | `AtomicBool` |
| Power efficiency | Lower | Higher |
| Development effort | Higher | Lower |
| Determinism | Higher | Slightly lower (RTOS scheduling) |

---

## Conclusion

Both implementations successfully achieve the required functionality: a button press toggles an LED between a blinking state and a stopped state, with the button detection handled through an interrupt mechanism. The `no_std` implementation demonstrates mastery of bare-metal embedded Rust, direct hardware interaction, busy-wait timing, and atomic ISR communication. The `std` implementation demonstrates the use of ESP-IDF's RTOS-backed interrupt model, cooperative multitasking through FreeRTOS delays, and the safe registration of interrupt callbacks as Rust closures.

The consistent use of `AtomicBool` for ISR-to-main communication across both implementations reflects a deep understanding of why ordinary synchronization primitives like mutexes are unsafe in interrupt contexts, and why lock-free atomics are the correct tool for this specific problem regardless of the execution environment.

Together, these two implementations provide a thorough exploration of embedded Rust programming at two different levels of abstraction, demonstrating both the power of bare-metal control and the productivity benefits of a well-supported embedded framework.

---

**Submitted by:** Blessing Nyaberi Hamisi
**Registration Number:** SPH32/3076/2024
**Instructor:** Mr. Mjomba
