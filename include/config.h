#pragma once
#include <stdint.h>

// ---- Location (Open-Meteo, no API key needed) ------------------------------
#define LOCATION_NAME   "ODTU, Ankara"
#define LATITUDE        39.8914f
#define LONGITUDE       32.7847f

// ---- Schedule (local time) ------------------------------------------------------
// The screen is redrawn every hour from cached data (no Wi-Fi), except in the
// quiet hours, when the board sleeps right through. A new forecast is downloaded
// at the hours below, and whenever MENU / the dial is pressed.
#define QUIET_START_H   0    // no wake-ups from 00:00 ...
#define QUIET_END_H     7    // ... until 07:00
constexpr uint8_t FETCH_HOURS_WEEKDAY[] = {7, 12, 16, 19, 22};      // Mon-Fri
constexpr uint8_t FETCH_HOURS_WEEKEND[] = {7, 10, 13, 16, 19, 22};  // Sat, Sun

// ---- Timing -----------------------------------------------------------------
#define WAKE_OFFSET_S       90   // wake this long after the hour (RTC clock drifts a little)
#define RETRY_MINUTES        5   // first retry after a failed download,
#define RETRY_MAX_MINUTES   60   //   doubling up to this
#define OFFLINE_AFTER_HOURS  6   // mark the screen "offline" when the data is this old
#define WIFI_TIMEOUT_MS  15000
#define HTTP_TIMEOUT_MS  10000

// ---- Display ------------------------------------------------------------------
// Set to 1 if the image comes out upside down on your board.
#define ROTATE_180 0

// ---- Board pins (from the Elecrow schematic) --------------------------------
#define PIN_EPD_PWR   7    // IO7_LCD_3.3_CTL, high = panel powered
#define PIN_EPD_SCK  12
#define PIN_EPD_MOSI 11
#define PIN_EPD_CS   14
#define PIN_EPD_DC   13
#define PIN_EPD_RST  10
#define PIN_EPD_BUSY  9
#define PIN_LED      19

#define PIN_BTN_MENU  2    // buttons are active low
#define PIN_BTN_EXIT  1
#define PIN_BTN_UP    6
#define PIN_BTN_DOWN  4
#define PIN_BTN_CONF  5
