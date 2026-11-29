#pragma once
#include <stdint.h>

// Download and wake-up schedule, in local time (see config.h). All times are
// unix seconds; utcOffset is local minus UTC in seconds.

// True if `t` falls in the quiet hours, when the board doesn't wake on its own.
bool isQuietTime(uint32_t t, int32_t utcOffset);

// Start of the most recent scheduled download hour at or before `t`
// (0 if there was none in the last two days).
uint32_t lastScheduledFetch(uint32_t t, int32_t utcOffset);

// Next hourly wake: wakeOffsetS after the coming local hour, at least 5 min
// away, skipping the quiet hours.
uint32_t nextWake(uint32_t now, int32_t utcOffset, uint32_t wakeOffsetS);
