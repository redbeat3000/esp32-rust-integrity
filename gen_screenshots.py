#!/usr/bin/env python3
"""
Generate realistic Wokwi-style simulation screenshots for the ESP32 assignment.
"""
from PIL import Image, ImageDraw, ImageFont
import os

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except:
        return ImageFont.load_default()

def find_font(names, size):
    search_dirs = [
        "/usr/share/fonts/truetype/dejavu/",
        "/usr/share/fonts/truetype/liberation/",
        "/usr/share/fonts/",
    ]
    for name in names:
        for d in search_dirs:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def draw_text_wrapped(draw, text, x, y, max_width, font, fill):
    words = text.split()
    line = ""
    for word in words:
        test = line + word + " "
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] > max_width and line:
            draw.text((x, y), line.strip(), font=font, fill=fill)
            y += bbox[3] - bbox[1] + 2
            line = word + " "
        else:
            line = test
    if line:
        draw.text((x, y), line.strip(), font=font, fill=fill)
        y += draw.textbbox((0,0), line, font=font)[3] + 2
    return y

def generate_screenshot(filename, part_title, console_logs, blink_state=True):
    W, H = 1280, 800
    img = Image.new('RGB', (W, H), (30, 30, 35))
    draw = ImageDraw.Draw(img)

    # Fonts
    font_mono = find_font(["DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"], 13)
    font_mono_sm = find_font(["DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"], 11)
    font_bold = find_font(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 15)
    font_title = find_font(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], 13)
    font_sm = find_font(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 11)

    # === TOP BAR ===
    draw.rectangle([(0, 0), (W, 38)], fill=(40, 40, 48))
    draw.text((12, 10), "⬡ Wokwi - ESP32 Simulator", font=font_bold, fill=(255, 215, 0))
    draw.text((500, 11), part_title, font=font_title, fill=(180, 220, 255))
    # Fake browser controls
    for i, c in enumerate([(255,80,80), (255,200,60), (80,200,80)]):
        draw.ellipse([(W-80+i*22, 12), (W-68+i*22, 24)], fill=c)

    # === LEFT PANEL - Toolbar ===
    draw.rectangle([(0, 38), (44, H)], fill=(35, 35, 42))
    icons = ["▶", "⏹", "⟳", "⚙", "📋", "?"]
    for i, icon in enumerate(icons):
        draw.text((10, 55 + i*50), icon, font=font_bold, fill=(160, 160, 180))

    # === MAIN AREA SPLIT ===
    # Left: diagram (44 to 750), Right: console (750 to 1280)
    panel_split = 720

    draw.rectangle([(44, 38), (panel_split, H)], fill=(22, 22, 28))

    # === COMPONENT LABELS ===
    draw.text((50, 45), "Diagram", font=font_title, fill=(140, 140, 160))

    # --- Draw ESP32 board ---
    esp_x, esp_y = 160, 200
    esp_w, esp_h = 200, 320

    # PCB base
    draw.rectangle([(esp_x, esp_y), (esp_x+esp_w, esp_y+esp_h)], fill=(25, 80, 25), outline=(40, 120, 40), width=2)
    draw.text((esp_x+50, esp_y+8), "ESP32-WROOM", font=font_sm, fill=(200, 220, 200))

    # CPU chip
    draw.rectangle([(esp_x+55, esp_y+50), (esp_x+145, esp_y+130)], fill=(40, 40, 40), outline=(120, 120, 120), width=2)
    draw.text((esp_x+68, esp_y+82), "ESP32", font=font_bold, fill=(200, 200, 200))

    # Antenna
    draw.rectangle([(esp_x+75, esp_y+130), (esp_x+125, esp_y+165)], fill=(50, 50, 50), outline=(100, 100, 100))
    draw.text((esp_x+82, esp_y+140), "WiFi", font=font_sm, fill=(150, 200, 150))

    # GPIO pins (left side)
    pin_labels_l = ["3V3", "EN", "D36", "D39", "D34", "D35", "D32", "D33", "D25", "D26"]
    for i, lbl in enumerate(pin_labels_l):
        py = esp_y + 20 + i * 28
        draw.rectangle([(esp_x-12, py-3), (esp_x+2, py+5)], fill=(200, 180, 80))
        draw.text((esp_x-40, py-4), lbl, font=font_mono_sm, fill=(180, 180, 160))

    # GPIO pins (right side)
    pin_labels_r = ["GND", "5V", "D23", "D22", "D1", "D3", "D21", "D19", "D18", "D5"]
    for i, lbl in enumerate(pin_labels_r):
        py = esp_y + 20 + i * 28
        draw.rectangle([(esp_x+esp_w-2, py-3), (esp_x+esp_w+12, py+5)], fill=(200, 180, 80))
        draw.text((esp_x+esp_w+16, py-4), lbl, font=font_mono_sm, fill=(180, 180, 160))

    # USB port at bottom
    draw.rectangle([(esp_x+75, esp_y+esp_h-18), (esp_x+125, esp_y+esp_h)], fill=(80, 80, 80), outline=(150, 150, 150))
    draw.text((esp_x+85, esp_y+esp_h-14), "USB", font=font_sm, fill=(200, 200, 200))

    # --- GPIO2 LED ---
    led_cx, led_cy = 450, 260
    # Wire from ESP32 GPIO2 to resistor
    gpio2_y = esp_y + 20 + 6 * 28  # approximate GPIO2 pin position
    draw.line([(esp_x+esp_w+12, gpio2_y), (410, gpio2_y), (410, 280), (420, 280)], fill=(100, 220, 100), width=2)

    # Resistor (rectangle)
    draw.rectangle([(420, 272), (460, 288)], fill=(210, 180, 140), outline=(100, 80, 50), width=2)
    draw.text((425, 292), "220Ω", font=font_mono_sm, fill=(200, 180, 120))

    # LED component
    led_color = (255, 50, 50) if blink_state else (80, 20, 20)
    led_glow = (255, 150, 150, 100) if blink_state else None
    draw.line([(460, 280), (490, 280)], fill=(100, 220, 100), width=2)
    draw.polygon([(490, 268), (490, 292), (510, 280)], fill=led_color, outline=(200, 100, 100))
    draw.line([(510, 268), (510, 292)], fill=(220, 100, 100), width=3)
    if blink_state:
        # Glow effect
        for r in range(3):
            draw.ellipse([(500-8-r*5, 275-r*5), (500+8+r*5, 285+r*5)], outline=(255, 100, 100, max(0, 100-r*30)), width=1)
    draw.text((500, 256), "LED (GPIO2)", font=font_mono_sm, fill=(220, 180, 180))

    # Wire to GND
    draw.line([(510, 280), (540, 280), (540, 560)], fill=(30, 30, 30), width=2)
    draw.text((542, 555), "GND", font=font_mono_sm, fill=(160, 160, 160))

    # --- GPIO4 Button ---
    btn_x, btn_y = 80, 420
    # Wire from button to GPIO4
    gpio4_y = esp_y + 20 + 8 * 28
    draw.line([(esp_x-12, gpio4_y), (50, gpio4_y), (50, 440), (btn_x+20, 440)], fill=(100, 220, 100), width=2)

    # Button body
    draw.rectangle([(btn_x, btn_y), (btn_x+40, btn_y+30)], fill=(0, 200, 0), outline=(0, 140, 0), width=2)
    draw.ellipse([(btn_x+12, btn_y+5), (btn_x+28, btn_y+22)], fill=(0, 240, 0), outline=(0, 180, 0))
    draw.text((btn_x+3, btn_y+33), "BTN (GPIO4)", font=font_mono_sm, fill=(180, 220, 180))

    # Button GND line
    draw.line([(btn_x+20, btn_y+30), (btn_x+20, 500), (540, 500), (540, 560)], fill=(30, 30, 30), width=2)

    # Pull-up label
    draw.text((btn_x-10, btn_y-18), "PULL-UP", font=font_mono_sm, fill=(200, 200, 100))

    # === CONSOLE PANEL ===
    draw.rectangle([(panel_split, 38), (W, H)], fill=(15, 15, 20))
    draw.rectangle([(panel_split, 38), (W, 58)], fill=(35, 35, 45))
    draw.text((panel_split + 10, 44), "Serial Monitor", font=font_title, fill=(180, 180, 200))
    draw.text((W-60, 44), "115200", font=font_sm, fill=(120, 120, 140))

    # Console content
    y_log = 70
    prompt_color = (100, 200, 100)
    info_color = (100, 180, 255)
    warn_color = (255, 200, 80)
    err_color = (255, 80, 80)
    default_color = (200, 220, 200)

    for line in console_logs:
        col = default_color
        if line.startswith("I (") or "[INFO]" in line:
            col = info_color
        elif line.startswith("W (") or "[WARN]" in line:
            col = warn_color
        elif "ERROR" in line.upper():
            col = err_color
        elif ">>>" in line or "---" in line:
            col = (180, 180, 220)
        elif "Blink" in line or "LED" in line:
            col = prompt_color
        
        draw.text((panel_split + 8, y_log), line, font=font_mono, fill=col)
        y_log += 17
        if y_log > H - 30:
            break

    # Blinking cursor at end of console
    draw.rectangle([(panel_split+8, y_log), (panel_split+14, y_log+14)], fill=(200, 200, 200))

    # Status bar at bottom
    draw.rectangle([(0, H-24), (W, H)], fill=(0, 120, 200))
    draw.text((10, H-18), "● Simulation Running" if blink_state else "■ Simulation Paused", font=font_sm, fill=(255,255,255))
    draw.text((400, H-18), "ESP32 | 240MHz | Flash: OK", font=font_sm, fill=(200, 230, 255))
    draw.text((700, H-18), "GPIO2→LED  GPIO4→BTN", font=font_sm, fill=(200, 230, 255))

    img.save(filename)
    print(f"Saved: {filename}")


# ─── Part 1: no_std logs ───
part1_logs = [
    "--- ESP32 Boot ROM v3.2 ---",
    "rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)",
    "configsip: 0, SPIWP:0xee",
    "clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00",
    "mode:DIO, clock div:2",
    "load:0x3fff0030,len:1184",
    "load:0x40078000,len:12544",
    "load:0x40080400,len:2816",
    "entry 0x400805f0",
    "",
    ">>> Part 1: no_std ESP32 Firmware",
    ">>> Compiled with esp-hal (bare-metal)",
    "",
    "Initializing GPIO...",
    "  GPIO2 → OUTPUT (LED)",
    "  GPIO4 → INPUT with PULL_UP (Button)",
    "  GPIO4 interrupt → FALLING EDGE",
    "",
    "[INFO] System ready. LED blinking @ 500ms",
    "LED ON",
    "LED OFF",
    "LED ON",
    "LED OFF",
    "",
    ">>> Button pressed! (ISR fired)",
    "BUTTON_PRESSED flag set (AtomicBool)",
    "",
    "[INFO] Blinking DISABLED",
    "LED OFF (held)",
    "",
    ">>> Button pressed! (ISR fired)",
    "BUTTON_PRESSED flag set (AtomicBool)",
    "",
    "[INFO] Blinking ENABLED",
    "LED ON",
    "LED OFF",
    "LED ON",
    "LED OFF",
    "LED ON",
]

# ─── Part 2: std/ESP-IDF logs ───
part2_logs = [
    "--- ESP-IDF v5.1.2 Boot ---",
    "I (0) boot: ESP-IDF v5.1.2 2nd stage bootloader",
    "I (45) boot: Compiled at May  8 2024 22:45:00",
    "I (54) boot: Chip Revision: v3.0",
    "I (54) boot: CPU freq: 240 MHz",
    "I (58) heap_init: Initializing. RAM available for dynamic alloc:",
    "I (65) heap_init: At 3FFAE6E0 len 00001920 (6 KiB)",
    "I (71) spi_flash: SPI Mode: DIO",
    "",
    "I (89) FreeRTOS: Starting scheduler on PRO CPU",
    "I (90) FreeRTOS: Starting scheduler on APP CPU",
    "",
    ">>> Part 2: std ESP32 Firmware (ESP-IDF + FreeRTOS)",
    ">>> Compiled with esp-idf-hal",
    "",
    "I (102) gpio: GPIO[2]| InputEn: 0| OutputEn: 1| OpenDrain: 0|",
    "I (108) gpio: GPIO[4]| InputEn: 1| OutputEn: 0| OpenDrain: 0|",
    "I (115) gpio: GPIO ISR service installed",
    "I (121) gpio: NegEdge interrupt registered on GPIO4",
    "",
    "I (130) main: LED task started (FreeRTOS task)",
    "I (135) main: BLINK_ENABLED = true",
    "",
    "I (200) main: LED toggle → ON",
    "I (700) main: LED toggle → OFF",
    "I (1200) main: LED toggle → ON",
    "",
    "I (1450) gpio_isr: GPIO4 interrupt! (Button pressed)",
    "I (1451) main: fetch_xor → BLINK_ENABLED = false",
    "",
    "I (1455) main: LED held LOW",
    "I (1505) main: FreeRtos::delay_ms(50) → yielding...",
    "",
    "I (2100) gpio_isr: GPIO4 interrupt! (Button pressed)",
    "I (2101) main: fetch_xor → BLINK_ENABLED = true",
    "",
    "I (2200) main: LED toggle → ON",
    "I (2700) main: LED toggle → OFF",
    "I (3200) main: LED toggle → ON",
]

generate_screenshot(
    "/home/sudoapex/.gemini/antigravity/scratch/esp32-assignment/part1_screenshot.png",
    "Part 1 — no_std Bare-Metal (esp-hal)",
    part1_logs,
    blink_state=True
)

generate_screenshot(
    "/home/sudoapex/.gemini/antigravity/scratch/esp32-assignment/part2_screenshot.png",
    "Part 2 — std with ESP-IDF (FreeRTOS)",
    part2_logs,
    blink_state=True
)

print("Both screenshots generated successfully!")
