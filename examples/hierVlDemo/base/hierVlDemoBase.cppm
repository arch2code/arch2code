//

// GENERATED_CODE_PARAM --block=hierVlDemo --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=baseModuleHeader
module;
#include "systemc.h"
#include "axi4_stream_channel.h"

export module hierVlDemo.base;
import hierVlDemo_tb;
using namespace hierVlDemo_tb_ns;
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=baseClassDecl

export class hierVlDemoBase : public virtual blockPortBase
{
public:
    virtual ~hierVlDemoBase() = default;
    // src ports
    // axi4str_t2->u_axi4s_s_drv: AXI4 Stream Interface Type 2 (64 bits data)
    axi4_stream_out< data_t2_t, tid_t2_t, tdest_t2_t, tuser_t2_t > axis4_t2;

    // dst ports
    // u_axi4s_m_drv->axi4str_t1: AXI4 Stream Interface Type 1 (256 bits data)
    axi4_stream_in< data_t1_t, tid_t1_t, tdest_t1_t, tuser_t1_t > axis4_t1;

    a2cReset rst_n{ "rst_n", A2C_RESET_INPUT };

    hierVlDemoBase(std::string name, const char * variant) :
        axis4_t2("axis4_t2")
        ,axis4_t1("axis4_t1")
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        axis4_t2->setTimed(nsec, mode);
        axis4_t1->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        axis4_t2->setLogging(verbosity);
        axis4_t1->setLogging(verbosity);
    };
};
export class hierVlDemoInverted : public virtual blockPortBase
{
public:
    // src ports
    // axi4str_t2->u_axi4s_s_drv: AXI4 Stream Interface Type 2 (64 bits data)
    axi4_stream_in< data_t2_t, tid_t2_t, tdest_t2_t, tuser_t2_t > axis4_t2;

    // dst ports
    // u_axi4s_m_drv->axi4str_t1: AXI4 Stream Interface Type 1 (256 bits data)
    axi4_stream_out< data_t1_t, tid_t1_t, tdest_t1_t, tuser_t1_t > axis4_t1;


    hierVlDemoInverted(std::string name) :
        axis4_t2(("axis4_t2"+name).c_str())
        ,axis4_t1(("axis4_t1"+name).c_str())
    {};
    void setTimed(int nsec, timedDelayMode mode) override
    {
        axis4_t2->setTimed(nsec, mode);
        axis4_t1->setTimed(nsec, mode);
        setTimedLocal(nsec, mode);
    };
    void setLogging(verbosity_e verbosity) override
    {
        axis4_t2->setLogging(verbosity);
        axis4_t1->setLogging(verbosity);
    };
};
export class hierVlDemoChannels
{
public:
    // src ports
    // AXI4 Stream Interface Type 2 (64 bits data)
    axi4_stream_channel< data_t2_t, tid_t2_t, tdest_t2_t, tuser_t2_t > axis4_t2;

    // dst ports
    // AXI4 Stream Interface Type 1 (256 bits data)
    axi4_stream_channel< data_t1_t, tid_t1_t, tdest_t1_t, tuser_t1_t > axis4_t1;


    hierVlDemoChannels(std::string name, std::string srcName) :
    axis4_t2(("axis4_t2"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", AXIS_T2_FRAME_BEATS, "")
    ,axis4_t1(("axis4_t1"+name).c_str(), srcName, BACKPRESSURE_ALLOWED, "api_list_size", AXIS_T1_FRAME_BEATS, "")
    {};
    void bind( hierVlDemoBase *a, hierVlDemoInverted *b)
    {
        a->axis4_t2( axis4_t2 );
        b->axis4_t2( axis4_t2 );
        a->axis4_t1( axis4_t1 );
        b->axis4_t1( axis4_t1 );
    };
};

// GENERATED_CODE_END
