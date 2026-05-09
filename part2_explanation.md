# Part 2 Explanation

The `std` implementation uses `esp-idf-hal` and `esp-idf-svc`, which run on top of the ESP-IDF framework and FreeRTOS. This allows us to use standard library features like `std::sync::atomic` and OS-level threads/interrupts.

- **Initialization**: We initialize the default logger and take peripherals (`Peripherals::take()`).
- **GPIO & ISR**: We configure `gpio2` as an output and `gpio4` as an input with an internal pull-up. Crucially, instead of polling the button in the main loop, we configure it to trigger an interrupt on the negative edge (when pressed, the signal goes from high to low).
- **Atomic State**: We use an `AtomicBool` wrapped in an `Arc` (`blinking`) to share state between the Interrupt Service Routine (ISR) and the main loop.
- **Interrupt Handler**: `button.subscribe(...)` registers a closure as the ISR. When the button is pressed, the ISR toggles the `AtomicBool` value. Note that the closure executed in the ISR must be fast and safe (using atomic operations is safe).
- **Control Loop**: The main loop simply checks the atomic `blinking` flag. If true, it toggles the LED and delays using `FreeRtos::delay_ms(500)`. If false, it keeps the LED low.
- **Delay**: `FreeRtos::delay_ms` yields the thread to the RTOS scheduler, allowing other tasks to run, which is more efficient than busy-waiting.
