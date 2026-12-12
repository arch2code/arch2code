#ifndef BFMBENCHSYS_H_
#define BFMBENCHSYS_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// The headers bfmBenchShared.h and the per-type lane headers use. Include this
// one in the global module fragment and those after the module's imports:
// they read YAML constants, so they belong to the module, and every header
// they need must already be in the global fragment.

#include <bit>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <format>
#include <functional>
#include <memory>
#include <optional>
#include <string>
#include <type_traits>
#include <vector>
#include "systemc.h"
#include "logging.h"
#include "axi4_stream_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include "notify_ack_channel.h"
#include "pop_ack_channel.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"
#include "rdy_vld_channel.h"
#include "bfmContractCheck.h"

#endif // BFMBENCHSYS_H_
