#![no_std]
#![no_main]

use core::cell::RefCell;
use core::sync::atomic::{AtomicBool, Ordering};
use critical_section::Mutex;
use esp_backtrace as _;
use esp_hal::{
    clock::ClockControl,
    delay::Delay,
    gpio::{Event, GpioPin, Input, PullUp, IO},
    peripherals::Peripherals,
    prelude::*,
    interrupt::{self, Priority},
};
use esp_println::println;

static BLINKING: AtomicBool = AtomicBool::new(true);
type ButtonPin = esp_hal::gpio::Gpio4<Input<PullUp>>;
static BUTTON: Mutex<RefCell<Option<ButtonPin>>> = Mutex::new(RefCell::new(None));

#[entry]
fn main() -> ! {
    let peripherals = Peripherals::take();
    let system = peripherals.SYSTEM.split();
    let clocks = ClockControl::boot_defaults(system.clock_control).freeze();

    let io = IO::new(peripherals.GPIO, peripherals.IO_MUX);
    
    let mut led = io.pins.gpio2.into_push_pull_output();
    let mut button = io.pins.gpio4.into_pull_up_input();
    
    button.listen(Event::FallingEdge);
    
    critical_section::with(|cs| {
        BUTTON.borrow(cs).replace(Some(button));
    });
    
    interrupt::enable(esp_hal::peripherals::Interrupt::GPIO, Priority::Priority1).unwrap();

    let delay = Delay::new(&clocks);

    println!("Starting main loop");

    loop {
        if BLINKING.load(Ordering::Relaxed) {
            led.toggle().unwrap();
            delay.delay_ms(500u32);
        } else {
            led.set_low().unwrap();
            delay.delay_ms(100u32);
        }
    }
}

#[handler]
fn GPIO() {
    critical_section::with(|cs| {
        if let Some(button) = BUTTON.borrow(cs).borrow_mut().as_mut() {
            button.clear_interrupt();
        }
    });
    
    let current = BLINKING.load(Ordering::Relaxed);
    BLINKING.store(!current, Ordering::Relaxed);
    
    println!("Button pressed! Blinking: {}", !current);
}
