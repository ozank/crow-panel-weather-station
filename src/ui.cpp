#include "ui.h"

#include <Fonts/FreeSans9pt7b.h>
#include <Fonts/FreeSansBold9pt7b.h>
#include <Fonts/FreeSansBold12pt7b.h>
#include <Fonts/FreeSans12pt7b.h>
#include <Fonts/FreeSansBold24pt7b.h>

#include "config.h"

namespace {

constexpr uint16_t BLACK = 1;
constexpr uint16_t WHITE = 0;

// ---- text helpers -------------------------------------------------------------

int16_t textWidth(GFXcanvas1 &c, const char *s) {
  int16_t x1, y1;
  uint16_t w, h;
  c.getTextBounds(s, 0, 0, &x1, &y1, &w, &h);
  return static_cast<int16_t>(w) + x1;
}

// Temperature with a drawn degree ring (the GFX fonts have no ° glyph). The ring
// sits at the top of the digits. Returns the x position after the ring.
int16_t printTemp(GFXcanvas1 &c, int16_t x, int16_t y, int value, const GFXfont *font, int ringR) {
  char buf[8];
  snprintf(buf, sizeof(buf), "%d", value);
  c.setFont(font);
  int16_t x1, y1;
  uint16_t gw, gh;
  c.getTextBounds("0", 0, 0, &x1, &y1, &gw, &gh);  // y1 = top of a digit relative to the baseline
  c.setCursor(x, y);
  c.print(buf);
  const int16_t cx = c.getCursorX() + ringR + 1;
  const int16_t cy = y + y1 + ringR;
  const int stroke = ringR >= 5 ? 3 : ringR >= 3 ? 2 : 1;
  for (int i = 0; i < stroke; i++) c.drawCircle(cx, cy, ringR - i, BLACK);
  return cx + ringR + 2;
}

void smallText(GFXcanvas1 &c, int16_t x, int16_t y, const char *s) {
  c.setFont(nullptr);  // built-in 6x8, y is the top edge
  c.setCursor(x, y);
  c.print(s);
}

void smallTextCentered(GFXcanvas1 &c, int16_t cx, int16_t y, const char *s) {
  smallText(c, cx - static_cast<int16_t>(strlen(s)) * 3, y, s);
}

// ---- icons ----------------------------------------------------------------------
// All icons are drawn from primitives so they scale to any size.

void cloudShape(GFXcanvas1 &c, float cx, float cy, float w, int grow, uint16_t col) {
  const float rBig = w * 0.24f, rLeft = w * 0.17f, rRight = w * 0.15f;
  const float bx = cx + w * 0.02f, by = cy - w * 0.06f;
  const float lx = cx - w * 0.26f, ly = cy + w * 0.05f;
  const float rx = cx + w * 0.30f, ry = cy + w * 0.07f;
  c.fillCircle(bx, by, rBig + grow, col);
  c.fillCircle(lx, ly, rLeft + grow, col);
  c.fillCircle(rx, ry, rRight + grow, col);
  const float bottom = ly + rLeft;
  c.fillRect(lx, by, rx - lx, bottom - by + grow, col);
}

// Outlined cloud with a white body; covers whatever is behind it.
void cloud(GFXcanvas1 &c, float cx, float cy, float w) {
  const int stroke = w >= 24 ? 2 : 1;
  cloudShape(c, cx, cy, w, stroke, BLACK);
  cloudShape(c, cx, cy, w, 0, WHITE);
}

void sun(GFXcanvas1 &c, float cx, float cy, float s) {
  const float r = s * 0.2f;
  c.fillCircle(cx, cy, r, BLACK);
  for (int i = 0; i < 8; i++) {
    const float a = i * PI / 4;
    const float r1 = r + s * 0.08f, r2 = r + s * 0.2f;
    c.drawLine(cx + cosf(a) * r1, cy + sinf(a) * r1, cx + cosf(a) * r2, cy + sinf(a) * r2, BLACK);
    if (s >= 24)
      c.drawLine(cx + cosf(a) * r1 + 1, cy + sinf(a) * r1, cx + cosf(a) * r2 + 1, cy + sinf(a) * r2, BLACK);
  }
}

void moon(GFXcanvas1 &c, float cx, float cy, float s) {
  const float r = s * 0.3f;
  c.fillCircle(cx, cy, r, BLACK);
  c.fillCircle(cx + r * 0.55f, cy - r * 0.35f, r * 0.85f, WHITE);
}

void rainLines(GFXcanvas1 &c, float cx, float top, float s, int n, bool drizzle) {
  const float step = s * 0.22f;
  const float len = drizzle ? s * 0.08f : s * 0.2f;
  for (int i = 0; i < n; i++) {
    const float x = cx - step * (n - 1) / 2 + step * i;
    c.drawLine(x, top, x - len * 0.5f, top + len, BLACK);
    if (s >= 24) c.drawLine(x + 1, top, x + 1 - len * 0.5f, top + len, BLACK);
  }
}

void snowFlakes(GFXcanvas1 &c, float cx, float top, float s) {
  const float step = s * 0.24f, a = s >= 40 ? s * 0.07f : s >= 24 ? 3 : 2;
  for (int i = 0; i < 3; i++) {
    const float x = cx - step + step * i, y = top + (i == 1 ? a * 1.5f : a);
    c.drawLine(x - a, y, x + a, y, BLACK);
    c.drawLine(x, y - a, x, y + a, BLACK);
    c.drawLine(x - a + 1, y - a + 1, x + a - 1, y + a - 1, BLACK);
    c.drawLine(x - a + 1, y + a - 1, x + a - 1, y - a + 1, BLACK);
  }
}

void bolt(GFXcanvas1 &c, float cx, float top, float s) {
  const float h = s * 0.34f, w = s * 0.14f;
  c.fillTriangle(cx + w * 0.3f, top, cx - w, top + h * 0.55f, cx + w * 0.2f, top + h * 0.55f, BLACK);
  c.fillTriangle(cx - w * 0.2f, top + h * 0.45f, cx + w, top + h * 0.45f, cx - w * 0.4f, top + h, BLACK);
}

// Draws the icon for a WMO weather code centred on (cx, cy) in an s x s box.
void weatherIcon(GFXcanvas1 &c, int cx, int cy, int s, uint8_t code, bool isDay) {
  const float f = s;
  auto sky = [&](float x, float y, float size) {
    if (isDay) sun(c, x, y, size);
    else moon(c, x, y, size);
  };

  if (code == 0) {  // clear
    sky(cx, cy, f);
  } else if (code <= 2) {  // mainly clear / partly cloudy
    sky(cx - f * 0.16f, cy - f * 0.14f, f * 0.8f);
    cloud(c, cx + f * 0.08f, cy + f * 0.12f, f * 0.72f);
  } else if (code == 3) {  // overcast
    cloud(c, cx, cy, f * 0.95f);
  } else if (code == 45 || code == 48) {  // fog
    for (int i = 0; i < 4; i++) {
      const int y = cy - f * 0.3f + i * f * 0.2f;
      const int x0 = cx - f * 0.4f + (i % 2) * f * 0.1f;
      c.drawFastHLine(x0, y, f * 0.7f, BLACK);
      if (s >= 24) c.drawFastHLine(x0, y + 1, f * 0.7f, BLACK);
    }
  } else if (code >= 95) {  // thunderstorm
    cloud(c, cx, cy - f * 0.14f, f * 0.9f);
    bolt(c, cx, cy + f * 0.12f, f);
  } else if ((code >= 71 && code <= 77) || code == 85 || code == 86) {  // snow
    cloud(c, cx, cy - f * 0.14f, f * 0.9f);
    snowFlakes(c, cx, cy + f * 0.2f, f);
  } else if (code >= 51 && code <= 57) {  // drizzle
    cloud(c, cx, cy - f * 0.14f, f * 0.9f);
    rainLines(c, cx, cy + f * 0.2f, f, 4, true);
  } else if ((code >= 61 && code <= 67) || (code >= 80 && code <= 82)) {  // rain / showers
    cloud(c, cx, cy - f * 0.14f, f * 0.9f);
    rainLines(c, cx, cy + f * 0.18f, f, 3, false);
  } else {
    cloud(c, cx, cy, f * 0.9f);
  }
}

// ---- layout ---------------------------------------------------------------------
//
// Made for a quick look on the way out: now and the next 24 hours.
//
//   0 +---------------------------------+----------------------+
//     |                                 | Next 24h             |
//     |  icon        24°                | 28° / 15°            |
//     |                            14:30| [umbrella] 85%       |  (time inverted when offline)
//     | Feels 22°                       |                      |
//  72 +--------+--------+--------+--------+--------+-----------+
//     | 16  60%| 20  80%| 00     | 04     | 08     | 12        |
//     |  ico   |  ico   |  ico   |  ico   |  ico   |  ico      |
//     |  22°   |  18°   |  16°   |  13°   |  11°   |  16°      |
// 122 +--------+--------+--------+--------+--------+-----------+

constexpr int SPLIT_X = 136;  // now | next 24 h
constexpr int STRIP_Y = 72;   // top block | hourly strip

int slotX(int i) { return i * 250 / HOURS; }

int16_t tempWidth(GFXcanvas1 &c, int value, const GFXfont *font, int ringR) {
  char buf[8];
  snprintf(buf, sizeof(buf), "%d", value);
  c.setFont(font);
  return textWidth(c, buf) + 2 * ringR + 3;
}

// Umbrella, centred on cx, top at y, roughly s x s.
void umbrella(GFXcanvas1 &c, int cx, int y, int s) {
  const int r = s / 2;
  const int cy = y + r;
  c.fillCircle(cx, cy, r, BLACK);
  c.fillRect(cx - r, cy + 1, 2 * r + 1, r, WHITE);  // keep the top half
  const int sr = r / 3;                              // scalloped edge
  for (int i = -1; i <= 1; i++) c.fillCircle(cx + i * 2 * sr, cy + 1, sr - 1, WHITE);
  const int hBot = y + s;
  c.drawFastVLine(cx, cy - 1, hBot - cy, BLACK);
  c.drawFastVLine(cx + 1, cy - 1, hBot - cy, BLACK);
  c.drawLine(cx, hBot, cx - 3, hBot, BLACK);
  c.drawLine(cx - 4, hBot - 1, cx - 4, hBot - 3, BLACK);
}

// Small rain drop for the hourly strip, top at y.
void drop(GFXcanvas1 &c, int cx, int y) {
  c.fillTriangle(cx, y, cx - 2, y + 4, cx + 2, y + 4, BLACK);
  c.fillCircle(cx, y + 5, 2, BLACK);
}

void drawNow(GFXcanvas1 &c, const Weather &w, bool offline) {
  const int t = lroundf(w.temp);
  const int tw = tempWidth(c, t, &FreeSansBold24pt7b, 5);
  const int tx = SPLIT_X - 6 - tw;  // temperature right-aligned
  const int iconS = constrain(tx - 8, 30, 48);
  weatherIcon(c, 4 + iconS / 2, 26, iconS, w.code, w.isDay);
  printTemp(c, tx, 44, t, &FreeSansBold24pt7b, 5);

  c.setFont(&FreeSans9pt7b);
  c.setCursor(5, 65);
  c.print("Feels");
  printTemp(c, c.getCursorX() + 5, 65, lroundf(w.feels), &FreeSansBold9pt7b, 2);

  // Time of the last download; shown inverted when the data is stale (offline).
  const int ux = SPLIT_X - 5 - static_cast<int16_t>(strlen(w.updated)) * 6;
  if (offline) {
    c.fillRect(ux - 2, 56, strlen(w.updated) * 6 + 3, 11, BLACK);
    c.setTextColor(WHITE);
  }
  smallText(c, ux, 58, w.updated);
  c.setTextColor(BLACK);

  c.drawFastVLine(SPLIT_X, 0, STRIP_Y, BLACK);
}

void drawNext24(GFXcanvas1 &c, const Weather &w) {
  const int x = SPLIT_X + 6;

  c.setFont(&FreeSansBold9pt7b);
  c.setCursor(x, 14);
  c.print("Next 24h");

  // High / low
  int16_t cx = printTemp(c, x, 41, w.tMax, &FreeSansBold12pt7b, 3);
  c.setFont(&FreeSans12pt7b);
  c.setCursor(cx + 1, 41);
  c.print("/");
  printTemp(c, c.getCursorX() + 3, 41, w.tMin, &FreeSans12pt7b, 3);

  // Highest chance of rain
  umbrella(c, x + 8, 48, 16);
  char buf[16];
  snprintf(buf, sizeof(buf), "%u%%", w.precipPct);
  c.setFont(&FreeSansBold12pt7b);
  c.setCursor(x + 24, 64);
  c.print(buf);
}

void drawStrip(GFXcanvas1 &c, const Weather &w) {
  c.drawFastHLine(0, STRIP_Y, c.width(), BLACK);
  c.drawFastHLine(0, STRIP_Y + 1, c.width(), BLACK);

  for (int i = 0; i < HOURS; i++) {
    const HourSlot &h = w.hours[i];
    const int x = slotX(i), sw = slotX(i + 1) - x;
    const int mid = x + sw / 2;
    if (i > 0) c.drawFastVLine(x, STRIP_Y + 2, c.height() - STRIP_Y - 2, BLACK);

    char buf[8];
    snprintf(buf, sizeof(buf), "%02u", h.hour);
    if (h.precipPct >= 20) {
      smallText(c, x + 3, STRIP_Y + 5, buf);
      snprintf(buf, sizeof(buf), "%u%%", h.precipPct);
      smallText(c, x + sw - 2 - static_cast<int>(strlen(buf)) * 6, STRIP_Y + 5, buf);
    } else {
      smallTextCentered(c, mid, STRIP_Y + 5, buf);
    }

    weatherIcon(c, mid, 96, 22, h.code, h.isDay);

    const int tw = tempWidth(c, h.temp, &FreeSansBold9pt7b, 2);
    printTemp(c, mid - tw / 2 + 1, 119, h.temp, &FreeSansBold9pt7b, 2);
  }
}

}  // namespace

void drawForecast(GFXcanvas1 &c, const Weather &w, bool offline) {
  c.fillScreen(WHITE);
  c.setTextColor(BLACK);
  c.setTextWrap(false);
  drawNow(c, w, offline);
  drawNext24(c, w);
  drawStrip(c, w);
}

void drawMessage(GFXcanvas1 &c, const char *title, const char *detail) {
  c.fillScreen(WHITE);
  c.setTextColor(BLACK);
  c.setTextWrap(false);
  c.setFont(&FreeSansBold12pt7b);
  c.setCursor((c.width() - textWidth(c, title)) / 2, 58);
  c.print(title);
  smallTextCentered(c, c.width() / 2, 72, detail);
}
