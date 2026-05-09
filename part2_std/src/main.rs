use esp_idf_hal::delay::FreeRtos;
use esp_idf_hal::gpio::{InterruptType, PinDriver, Pull};
use esp_idf_hal::peripherals::Peripherals;
use esp_idf_svc::log::EspLogger;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;

fn main() -> anyhow::Result<()> {
    esp_idf_sys::link_patches();
    EspLogger::initialize_default();

    let peripherals = Peripherals::take()?;

    let mut led = PinDriver::output(peripherals.pins.gpio2)?;
    let mut button = PinDriver::input(peripherals.pins.gpio4)?;

    button.set_pull(Pull::Up)?;
    button.set_interrupt_type(InterruptType::NegEdge)?;

    let blinking = Arc::new(AtomicBool::new(true));
    let blinking_isr = blinking.clone();

    // Register ISR
    unsafe {
        button.subscribe(move || {
            let current = blinking_isr.load(Ordering::Relaxed);
            blinking_isr.store(!current, Ordering::Relaxed);
        })?;
    }

    button.enable_interrupt()?;

    log::info!("Starting main loop");

    loop {
        if blinking.load(Ordering::Relaxed) {
            led.toggle()?;
            FreeRtos::delay_ms(500);
        } else {
            led.set_low()?;
            FreeRtos::delay_ms(100);
        }
    }
}
