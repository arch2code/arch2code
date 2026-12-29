#ifndef WATCHDOG_H
#define WATCHDOG_H
// copyright QiStor 2025
#include "systemc.h"
#include "a2cMtSync.h"
class watchDog
{
public:
    static bool tickled;
    static bool enabled;
    static sc_time timeout;
    static bool isTimeout;
    static uint64_t enablers;
    static uint64_t enableVotes;
    // Set by the UVM testbench config: the models may idle while the UVM test
    // waits, and the UVM flow bounds stalls itself.
    static bool stallCheckDisabledByUvm;
    static void registerEnabler(void) {enablers++;}; // to enable or disable the watchdog you must be an enabler
    static void tickleWatchdog(void) {
        if (__builtin_expect(a2c_mt::enabled(), 0)) {
            __atomic_store_n(&tickled, true, __ATOMIC_RELAXED);
        } else {
            tickled = true;
        }
    }; // tickle the watchdog to prevent timeout
    static bool watchDogIsExpired(void) {return isTimeout;};
    static void enableWatchdog(void); // must be called by all enablers to enable the watchdog
    static void disableWatchdog(void); 
};

// Watchdog process body; sc_main spawns it once per run.
void watchDogHandler(void);

#endif //WATCHDOG_H
