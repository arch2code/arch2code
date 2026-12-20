#ifndef A2C_ENV_H
#define A2C_ENV_H
// copyright the arch2code project contributors, see
// https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include <cstdlib>
#include <cstring>

// An on/off environment switch (A2C_BFM_POLL, A2C_VL_FALL_EVAL): on only for
// "1", "true" or "yes"; "0", any other value, empty or unset is off.
inline bool a2cEnvOn(const char *name) {
    const char *v = std::getenv(name);
    return v != nullptr && (!std::strcmp(v, "1") || !std::strcmp(v, "true") || !std::strcmp(v, "yes"));
}

#endif /* A2C_ENV_H */
