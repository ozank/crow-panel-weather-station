#include "schedule.h"

#include <stddef.h>

#include "config.h"

namespace {

int64_t toLocal(uint32_t t, int32_t off) { return static_cast<int64_t>(t) + off; }
int localHour(int64_t local) { return static_cast<int>((local % 86400) / 3600); }
// 0 = Sunday; 1970-01-01 was a Thursday.
int weekday(int64_t local) { return static_cast<int>((local / 86400 + 4) % 7); }

bool quietHour(int h) {
  if (QUIET_START_H <= QUIET_END_H) return h >= QUIET_START_H && h < QUIET_END_H;
  return h >= QUIET_START_H || h < QUIET_END_H;  // window crosses midnight
}

template <size_t N>
bool inList(const uint8_t (&list)[N], int h) {
  for (size_t i = 0; i < N; i++)
    if (list[i] == h) return true;
  return false;
}

bool fetchHour(int64_t local) {
  const int wd = weekday(local);
  const bool weekend = wd == 0 || wd == 6;
  const int h = localHour(local);
  return weekend ? inList(FETCH_HOURS_WEEKEND, h) : inList(FETCH_HOURS_WEEKDAY, h);
}

}  // namespace

bool isQuietTime(uint32_t t, int32_t utcOffset) { return quietHour(localHour(toLocal(t, utcOffset))); }

uint32_t lastScheduledFetch(uint32_t t, int32_t utcOffset) {
  int64_t hourStart = toLocal(t, utcOffset);
  hourStart -= hourStart % 3600;
  for (int i = 0; i < 48; i++, hourStart -= 3600)
    if (fetchHour(hourStart)) return static_cast<uint32_t>(hourStart - utcOffset);
  return 0;
}

uint32_t nextWake(uint32_t now, int32_t utcOffset, uint32_t wakeOffsetS) {
  const int64_t local = toLocal(now, utcOffset);
  int64_t target = local - local % 3600 + 3600 + wakeOffsetS;
  if (target - local < 300) target += 3600;
  for (int i = 0; i < 24 && quietHour(localHour(target)); i++) target += 3600;
  return static_cast<uint32_t>(target - utcOffset);
}
