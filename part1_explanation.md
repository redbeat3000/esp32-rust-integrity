# Part 1 Explanation

The `no_std` implementation uses the `esp-hal` crate, which provides low-level hardware abstraction without relying on the Rust standard library.

- **Initialization**: We take ownership of the peripherals (`Peripherals::take()`) and system components.
- **GPIO**: We configure `gpio2` as a push-pull output for the LED, and `gpio4` as a pull-up input for the button.
- **Control Loop**: In the main loop, we read the button state using `button.is_high()`. Since the button uses an internal pull-up resistor and connects to ground when pressed, `is_high()` returns `true` when the button is *not* pressed (unpressed state). When `is_high()` is `true`, we toggle the LED and delay for 500ms using `Delay::new()`. When `is_high()` is `false` (button is pressed), we turn off the LED (`led.set_low()`) and wait 100ms.
- **Delay**: `Delay` from `esp-hal::delay` provides busy-wait delays.
- **Memory/Runtime**: Since this is bare-metal (`no_std`), we define our own panic handler (using `esp_backtrace`) and entry point (`#[esp_hal_macro::entry]`).
