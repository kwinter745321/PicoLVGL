# README.md - Video121 

19 December 2026

# Scope
This is video 121 on an MicroPython/LVGL embedded solution. In today’s video we install a simple Timer project. Using the PicoTool, we created two UF2 files: (1) a Waveshare RP2350-Touch-LCD-2.8 [v1] "RPI Pico2" device, and (2) for a ST7796 Touch display for a generic "RPI Pico2W" board. The innovation is the UF2 files.  The file contains the firmware and flash (main.py and drivers).  Just hold the Boot button and drag the file.  Restart and the program runs. Plug your device into a desktop, and you have five seconds to Control C into REPL.  Then you can see the files, you can easily refactor for different hardware.

In this video, 
 - Demonstrate the Timer program.
 - Briefly describe the All-in-one [No wiring] Waveshare RP2350-Touch-LCD-2.8 Test Rig.
 - Briefly describe the ST7796 Touch display using a RPI Pico2W board.
 - Demonstrate the LVGL test_game-go_display.pyprogram showing the stone creation and removal.

The code for this video is available at the GitHub site:
https://github.com/kwinter745321/PicoLVGL/tree/main/Videos/video121

# Files
There are two UF2 files.

Press the Boot button on the RPI Pico2W device (or Waveshare device) and plug it in to your desktop.
Drag the appropriate file to the device; disconnect and re-connect the software will run in five seconds.

It should just work (but do let me know.)

# Firmware
  - For the generic ST7796 and RPI Pico 2W Device
    - pco2w_timer_st7796_v1.uf2

  - For the Waveshare RP2350-Touch-LCD-2.8 [v1] Device
    - pico2_timer_Waveshare-RP2350-Touch-LCD-2.8_v1.uf2

# Source
  - You do not need these (as they are embedded in the above uf2 files).
  - Desktop
    - These two files each auto run on the flash of the appropriate device.
  - Flash-ST7796
    - all of the files in the flash
  - Flash-Waveshare-RP2350-Touch-LCD-2.8_v1
    - all of the files in the flash
