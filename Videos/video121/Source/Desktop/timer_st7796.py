# ============================================================
# TIMER APPLICATION - LVGL 9.6 MicroPython
# Display: ST7796 480x320 Landscape
# Fonts: montserrat_14, montserrat_16, montserrat_24
# ============================================================

import lvgl as lv
import time
from machine import reset, Pin
from display_driver import disp, touch
import fs_driver

fs_drv = lv.fs_drv_t()
fs_driver.fs_register(fs_drv,'S')
firasansbold_64 = lv.binfont_create("S:font/FiraSansBold-64-2.bin" )
backlight = Pin(14,Pin.OUT)
backlight.on()
bat = Pin(26,Pin.IN, Pin.PULL_UP)  #here we used GPIO26
bat.value(1)
# ======================== COLOR CONSTANTS ========================
COLOR_BG_MAIN        = lv.color_hex(0x1A1A2E)   # Screen background
COLOR_BG_TIMER       = lv.color_hex(0x16213E)   # Timer display background
COLOR_BG_BTN         = lv.color_hex(0x0F3460)   # Button background
COLOR_TEXT_MAIN      = lv.color_hex(0xE0E0E0)   # Main text color
COLOR_TEXT_TIMER     = lv.color_hex(0x00FF41)   # Timer digits
COLOR_TEXT_BTN       = lv.color_hex(0xFFFFFF)   # Button text
COLOR_BORDER         = lv.color_hex(0x00ADB5)   # Border color
COLOR_BTN_PRESSED    = lv.color_hex(0x533483)   # Button pressed state
COLOR_MODE_BG        = lv.color_hex(0x0A0A1A)   # Mode panel background
COLOR_ALERT_RED      = lv.color_hex(0xFF0000)   # Alert color

# ======================== GLOBAL TIMER STATE ========================
set_min_val   = 1       # Minutes (1-99)
set_sec_val   = 0       # Seconds (0-59)
is_running    = False
is_countdown  = True    # True = countdown, False = countup
elapsed_sec   = 0       # Seconds elapsed
timer_start_ms = 0      # ms timestamp
target         = -1     # assumes countdown
alert_active   = False
alert_count    = 0

# ======================== FONT SETUP ========================
font_14 = lv.font_montserrat_14
font_16 = lv.font_montserrat_16
font_24 = firasansbold_64 ##lv.font_montserrat_24   #

# ======================== SCREEN SETUP ========================
scr = lv.obj()
scr.set_style_bg_color(COLOR_BG_MAIN, lv.PART.MAIN)
scr.remove_flag(lv.obj.FLAG.SCROLLABLE)

# ======================== TIMER DISPLAY ========================
timer_panel = lv.obj(scr)
timer_panel.set_size(300, 80)
timer_panel.align(lv.ALIGN.TOP_MID, 0, 20)
timer_panel.set_style_bg_color(COLOR_BG_TIMER, lv.PART.MAIN)
timer_panel.set_style_border_width(2, lv.PART.MAIN)
timer_panel.set_style_border_color(COLOR_BORDER, lv.PART.MAIN)
timer_panel.set_style_pad_all(0, lv.PART.MAIN)
timer_panel.remove_flag(lv.obj.FLAG.SCROLLABLE)

timer_label = lv.label(timer_panel)
timer_label.set_text("01:00")
timer_label.set_style_text_font(font_24, lv.PART.MAIN)
timer_label.set_style_text_color(COLOR_TEXT_TIMER, lv.PART.MAIN)
timer_label.align(lv.ALIGN.CENTER, 0, 0)

# Status Label (Running/Stopped)
status_label = lv.label(scr)
status_label.set_text("Stopped")
status_label.set_style_text_font(font_16, lv.PART.MAIN)
status_label.set_style_text_color(COLOR_TEXT_MAIN, lv.PART.MAIN)
status_label.set_pos(30, 190)

target_label = lv.label(scr)
target_label.set_style_text_font(font_16, lv.PART.MAIN)
target_label.set_style_text_color(COLOR_TEXT_MAIN, lv.PART.MAIN)
target_label.set_pos(30, 210)


# ======================== BUTTON CREATION HELPER ========================
def create_button(parent, text, x_off, y_off, w=100, h=45):
    btn = lv.button(parent)
    btn.set_size(w, h)
    btn.set_pos(x_off, y_off)
    btn.set_style_bg_color(COLOR_BG_BTN, lv.PART.MAIN)
    btn.set_style_text_font(font_16, lv.PART.MAIN)
    btn.set_style_text_color(COLOR_TEXT_BTN, lv.PART.MAIN)
    btn.set_style_border_width(1, lv.PART.MAIN)
    btn.set_style_border_color(COLOR_BORDER, lv.PART.MAIN)
    btn.set_style_pad_all(0, lv.PART.MAIN)

    lbl = lv.label(btn)
    lbl.set_text(text)
    lbl.set_style_text_font(font_16, lv.PART.MAIN)
    lbl.set_style_text_color(COLOR_TEXT_BTN, lv.PART.MAIN)
    lbl.align(lv.ALIGN.CENTER, 0, 0)
    return btn

# ======================== CONTROL PANEL ========================
btn_set_min = create_button(scr, "Set Minute", 50, 120, w=120)
btn_set_sec = create_button(scr, "Set Second", 190, 120, w=120)
btn_reset   = create_button(scr, "Repeat", 330, 120)
btn_clear   = create_button(scr, "Clear", 350, 185, w=80, h=45)

# Start/Stop placed below Set_Min, Set_Sec, Reset
btn_start_stop = create_button(scr, "Start/Stop", 170, 185, w=140, h=50)

# ======================== MODE RADIO BUTTONS ========================
mode_panel = lv.obj(scr)
mode_panel.set_size(480, 50)
mode_panel.align(lv.ALIGN.BOTTOM_MID, 0, -10)
mode_panel.set_style_bg_color(COLOR_MODE_BG, lv.PART.MAIN)
mode_panel.set_style_border_width(1, lv.PART.MAIN)
mode_panel.set_style_border_color(COLOR_BORDER, lv.PART.MAIN)
mode_panel.set_style_pad_all(0, lv.PART.MAIN)
mode_panel.remove_flag(lv.obj.FLAG.SCROLLABLE)

radio_countdown = lv.checkbox(mode_panel)
radio_countdown.add_flag(lv.obj.FLAG.CHECKABLE)
radio_countdown.set_size(150, 40)
radio_countdown.align(lv.ALIGN.LEFT_MID, 80, 10)
radio_countdown.set_style_bg_opa(lv.OPA.TRANSP, lv.PART.MAIN)
radio_countdown.set_style_text_font(font_16, lv.PART.MAIN)
radio_countdown.set_style_text_color(COLOR_TEXT_MAIN, lv.PART.MAIN)

rd_lbl_cd = lv.label(radio_countdown)
rd_lbl_cd.set_x(30)
rd_lbl_cd.set_text("Countdown")
rd_lbl_cd.set_style_text_font(font_16, lv.PART.MAIN)

radio_countup = lv.checkbox(mode_panel)
radio_countup.add_flag(lv.obj.FLAG.CHECKABLE)
radio_countup.set_size(150, 40)
radio_countup.align(lv.ALIGN.LEFT_MID, 280, 10)
radio_countup.set_style_bg_opa(lv.OPA.TRANSP, lv.PART.MAIN)
radio_countup.set_style_text_font(font_16, lv.PART.MAIN)
radio_countup.set_style_text_color(COLOR_TEXT_MAIN, lv.PART.MAIN)

rd_lbl_cu = lv.label(radio_countup)
rd_lbl_cu.set_x(30)
rd_lbl_cu.set_text("Countup")
rd_lbl_cu.set_style_text_font(font_16, lv.PART.MAIN)

radio_countdown.add_state(lv.STATE.CHECKED)

# ======================== DISPLAY UPDATE FUNCTION ========================
def update_display():
    global alert_count, alert_active, target, is_countdown, is_running
    if is_running:
        now_ms = time.ticks_ms()
        delta_ms = time.ticks_diff(now_ms, timer_start_ms)
        current_elapsed = delta_ms // 1000
    else:
        current_elapsed = elapsed_sec

    total_set = (set_min_val * 60) + set_sec_val
    if is_countdown:
        #total_set = (set_min_val * 60) + set_sec_val
        display_sec = total_set - current_elapsed
        if display_sec < 0: display_sec = 0
    else:
        # Countup logic: start from 0 and go up
        #total_set = (set_min_val * 60) + set_sec_val
        if is_running:
            display_sec = current_elapsed
        else:
            display_sec = total_set
            target = total_set

    minutes = display_sec // 60
    seconds = display_sec % 60
    if target > -1 and is_running:
        target_label.set_text(f"Target: {target+1}" if target > 0 else f"Target: {target}")
    else:
        target_label.set_text("")
    timer_label.set_text("{:02d}:{:02d}".format(minutes, seconds))
    
    # Alert Logic
    if is_running and display_sec == target and not alert_active:
        # Trigger alert if we reached the end (0 for countdown, or target for countup)
        # Note: For countup, "reaching goal" is defined as reaching target_set_val
        # In this simplified version, it triggers if it hits 00:00.
        # For a real countup goal, you'd compare display_sec against total_set.
        if is_countdown or (not is_countdown and display_sec == target):
            alert_active = True
            alert_count = 0
        # if is_countdown == False and display_sec == target:
        #     is_running = False

    # Visual Alert (Flash background 3 times)
    if alert_active:
        if alert_count % 2 == 0:
            btn_start_stop.set_style_bg_color(COLOR_ALERT_RED, lv.PART.MAIN)
        else:
            btn_start_stop.set_style_bg_color(COLOR_BG_BTN, lv.PART.MAIN)
        alert_count += 1
        
        if alert_count >= 6: # 3 flashes (on/off)
            alert_active = False
            # is_countdown = False
            is_running = False
            status_label.set_text("Running" if is_running else "Stopped")
            btn_start_stop.set_style_bg_color(COLOR_BG_BTN, lv.PART.MAIN)

# ======================== EVENT HANDLERS ========================
def on_set_min(e):
    """Increment minutes (1-99, wraps to 0)."""
    global set_min_val, is_running
    if is_running and is_countdown:
        return  # Can't change while running
    set_min_val += 1
    if set_min_val > 99:
        set_min_val = 0
    update_display()

def on_set_sec(e):
    """Increment seconds (0-59, wraps to 0)."""
    global set_sec_val, is_running
    if is_running and is_countdown:
        return  # Can't change while running
    set_sec_val += 1
    if set_sec_val > 59:
        set_sec_val = 0
    update_display()

def increment_min(e):
    global set_min_val, is_running
    if is_running and is_countdown: 
        return
    set_min_val = (set_min_val + 1) % 100
    update_display()

def increment_sec(e):
    global set_sec_val, is_running
    if is_running and is_countdown: 
        return
    set_sec_val = (set_sec_val + 1) % 60
    update_display()

def fast_increment_min(e):
    global set_min_val, is_running
    if is_running and is_countdown: 
        return
    set_min_val = (set_min_val + 5) % 100
    update_display()

def fast_increment_sec(e):
    global set_sec_val, is_running
    if is_running and is_countdown: 
        return
    set_sec_val = (set_sec_val + 5) % 60
    update_display()

def on_reset(e):
    global is_running, elapsed_sec, timer_start_ms, target
    is_running = False
    status_label.set_text("Running" if is_running else "Stopped")
    target = -1
    elapsed_sec = 0
    timer_start_ms = 0
    update_display()

def on_clear(e):
    global set_min_val, set_sec_val, is_running, elapsed_sec, timer_start_ms, target
    set_min_val = 0
    set_sec_val = 0
    is_running = False
    target = -1
    elapsed_sec = 0
    timer_start_ms = 0
    update_display()

def on_start_stop(e):
    global is_running, elapsed_sec, timer_start_ms, target, set_min_val, set_sec_val
    if is_running:
        now_ms = time.ticks_ms()
        elapsed_sec = time.ticks_diff(now_ms, timer_start_ms) // 1000
        is_running = False
        btn_start_stop.set_style_bg_color(COLOR_BG_BTN, lv.PART.MAIN)
    else:
        # Countup specific: start at zero
        if not is_countdown:
            elapsed_sec = 0
            target = (set_min_val * 60) + set_sec_val - 1 #count starts at 0
        else:
            target = 0
        timer_start_ms = time.ticks_ms()
        is_running = True
    
    status_label.set_text("Running" if is_running else "Stopped")
    update_display()

def on_mode_change(e):
    global is_countdown, is_running, elapsed_sec, timer_start_ms
    # Handle Mutual Exclusion
    clicked_obj = e.get_target_obj()
    if clicked_obj == radio_countdown:
        is_countdown = True
        radio_countup.remove_state(lv.STATE.CHECKED)
        radio_countdown.add_state(lv.STATE.CHECKED)
    else:
        is_countdown = False
        radio_countdown.remove_state(lv.STATE.CHECKED)
        radio_countup.add_state(lv.STATE.CHECKED)
    is_running = False
    elapsed_sec = 0
    timer_start_ms = 0
    update_display()

# ======================== ATTACH EVENTS ========================
btn_set_min.add_event_cb(on_set_min, lv.EVENT.CLICKED, None)
btn_set_sec.add_event_cb(on_set_sec, lv.EVENT.CLICKED, None)
btn_set_min.add_event_cb(fast_increment_min, lv.EVENT.LONG_PRESSED_REPEAT, None)
btn_set_sec.add_event_cb(fast_increment_sec, lv.EVENT.LONG_PRESSED_REPEAT, None)
btn_reset.add_event_cb(on_reset, lv.EVENT.CLICKED, None)
btn_clear.add_event_cb(on_clear, lv.EVENT.CLICKED, None)
btn_start_stop.add_event_cb(on_start_stop, lv.EVENT.CLICKED, None)
radio_countdown.add_event_cb(on_mode_change, lv.EVENT.VALUE_CHANGED, None)
radio_countup.add_event_cb(on_mode_change, lv.EVENT.VALUE_CHANGED, None)

mbox = None
def btn_event_cb(e):
    global mbox, done
    btn = e.get_target_obj()
    label = btn.get_child(0)
    txt = label.get_text()
    print(f"Button clicked: {label.get_text()}")
    if txt == "Apply":
        disp.clear(0x1A1A2E)
        done = True
    # Close the message box
    mbox.close()

def show_msg():
    global mbox
    # Pass None for a modal overlay
    mbox = lv.msgbox(None)
    mbox.add_title("Bat Pressed and Timer not Running")
    mbox.add_text("Do you want to exit?")
    mbox.add_close_button()
    # Add footer buttons and attach individual click events
    btn_apply = mbox.add_footer_button("Apply")
    btn_apply.add_event_cb(btn_event_cb, lv.EVENT.CLICKED, None)

    btn_cancel = mbox.add_footer_button("Cancel")
    btn_cancel.add_event_cb(btn_event_cb, lv.EVENT.CLICKED, None)
    mbox.center()

# ======================== MAIN LOOP ========================
# Show the screen
lv.screen_load(scr)

# Initial display update
update_display()

# Main loop - check timer every 100ms
done = False
while not done:
    lv.timer_handler()
    time.sleep_ms(50)
    bat_value = bat.value()
    if is_running == False and bat_value == 0:
        time.sleep_ms(100)
        show_msg()
    # Update display periodically if running
    if is_running:
        update_display()
