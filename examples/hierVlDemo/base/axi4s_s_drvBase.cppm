//

// GENERATED_CODE_PARAM --block=axi4s_s_drv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"

export module hierVlDemo_axi4s_s_drv.base;
import hierVlDemo_tb;
using namespace hierVlDemo_tb_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class axi4s_s_drvBase : public virtual blockPortBase
{
public:
    virtual ~axi4s_s_drvBase() = default;
    // dst ports
    // u_hierVlDemo->axi4str_t2: AXI4 Stream Interface Type 2 (64 bits data)
    axi4_stream_in< data_t2_t, tid_t2_t, tdest_t2_t, tuser_t2_t > axis4_t2;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    axi4s_s_drvBase(std::string name, const char * variant) :
        axis4_t2("axis4_t2")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        axis4_t2->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        axis4_t2->setLogging(verbosity);
    };
};
export class axi4s_s_drvInverted : public virtual blockPortBase
{
public:
    // dst ports
    // u_hierVlDemo->axi4str_t2: AXI4 Stream Interface Type 2 (64 bits data)
    axi4_stream_out< data_t2_t, tid_t2_t, tdest_t2_t, tuser_t2_t > axis4_t2;


    axi4s_s_drvInverted(std::string name) :
        axis4_t2(("axis4_t2"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        axis4_t2->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        axis4_t2->setLogging(verbosity);
    };
};
export class axi4s_s_drvChannels
{
public:
    // dst ports
    // AXI4 Stream Interface Type 2 (64 bits data)
    axi4_stream_channel< data_t2_t, tid_t2_t, tdest_t2_t, tuser_t2_t > axis4_t2;


    axi4s_s_drvChannels(std::string name, std::string srcName) :
    axis4_t2(("axis4_t2"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", AXIS_T2_FRAME_BEATS, "")
    {};
    void bind( axi4s_s_drvBase *a, axi4s_s_drvInverted *b)
    {
        a->axis4_t2( axis4_t2 );
        b->axis4_t2( axis4_t2 );
    };
};

// GENERATED_CODE_END
