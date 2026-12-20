#ifndef PORTBASE_H
#define PORTBASE_H
// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE
#include "trackerBase.h"
#include "log.h"
#include "blockBase.h"
#include "stringPingPong.h"
#include "sysc/kernel/sc_simcontext.h"
#include <string>

namespace sc_core {
class sc_prim_channel;
}

enum portType { PORTTYPE_IN, PORTTYPE_OUT, PORTTYPE_ANY };

// setCycleTransaction() can create or drop a channel's multicycle buffer, which
// a thread already blocked on the channel may be using, so a port declares it in
// its module's end_of_elaboration(). In the constructor the port is not bound yet
// (SC_ID_GET_IF_), and in before_end_of_elaboration() port-to-port bindings are
// not complete. Each channel's setCycleTransaction() asserts that the run has not
// started.
inline bool cycleTransactionDeclOpen()
{
    const sc_core::sc_status s = sc_core::sc_get_status();
    return s == sc_core::SC_ELABORATION || s == sc_core::SC_BEFORE_END_OF_ELABORATION ||
           s == sc_core::SC_END_OF_ELABORATION;
}
inline std::string cycleTransactionLateMsg(portType type_)
{
    const char *side = type_ == PORTTYPE_IN ? "PORTTYPE_IN" : type_ == PORTTYPE_OUT ? "PORTTYPE_OUT" : "PORTTYPE_ANY";
    return std::string("setCycleTransaction(") + side + ") called after elaboration, at " +
           sc_core::sc_time_stamp().to_string() +
           ". It can create or drop the channel's multicycle buffer, so declare it before the run starts, "
           "in end_of_elaboration() (axi4_stream_spec.md, rdy_vld_spec.md, axi_read_spec.md, axi_write_spec.md)";
}
// common functions to be overridden in the implementation
struct portBase  
{
public:
    virtual void setMultiDriver(std::string name, std::function<std::string(const uint64_t &value)> prt = nullptr) = 0;
    virtual std::shared_ptr<trackerBase> getTracker(void) = 0;
    virtual void setTeeBusy(bool busy) = 0;
    virtual void setTandem(void) = 0;
    virtual void setLogging(verbosity_e verbosity) = 0;
    virtual void setTimed(int nsec, timedDelayMode mode) = 0;
    virtual void setCycleTransaction(portType type_=PORTTYPE_ANY) {};
    virtual void setTimedDelayPtr(std::shared_ptr<timedDelayBase> pTimedDelay) {};
    virtual portBase* getPort(void) { return this; }
    virtual sc_core::sc_prim_channel* getChannel(void) { return nullptr; }
    virtual void setLogQueue(std::shared_ptr<stringPingPong> logQueue) {};
};


#endif //(PORTBASE_H)
