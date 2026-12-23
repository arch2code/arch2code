//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=clkGate --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module clkGate.block;
import clkGate.base;
import clkGate;
import clkGate_gateStim.base;
import clkGate_gateGen.base;
import clkGate_edgeCounter.base;
import clkGate_midBox.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace clkGate_ns;
export SC_MODULE(clkGate), public blockBase, public clkGateBase
{
private:

public:
    // channels
    // A change of a gate's enable, from an edge on
    push_ack_channel< clkGateEnSt > en;
    // A change of a gate's enable, from an edge on
    push_ack_channel< clkGateEnSt > en2;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qA;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qB;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qC;
    // How many edges of the counter's clock run in a range
    req_ack_channel< clkGateRangeSt, clkGateCountSt > qD;

    //instances contained in block
    std::shared_ptr<gateStimBase> uStim;
    std::shared_ptr<gateGenBase> uGate;
    std::shared_ptr<edgeCounterBase> uCountA;
    std::shared_ptr<midBoxBase> uMid;
    std::shared_ptr<edgeCounterBase> uCountC;
    std::shared_ptr<edgeCounterBase> uCountD;

    clkGate(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~clkGate() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(clkGate);

// === Block factory registration (clkGate) ===
void register_clkGate_variants() {
    instanceFactory::registerBlock("clkGate_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<clkGate>(blockName, variant, bbMode)); }, "", "clkGate");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _clkGate_registered = (register_clkGate_variants(), 0);
} // namespace
// === End block factory registration ===

clkGate::clkGate(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("clkGate", name(), bbMode)
        ,clkGateBase(name(), variant)
        ,en("gateGen_en", "gateStim")
        ,en2("midBox_en2", "gateStim")
        ,qA("edgeCounter_qA", "gateStim")
        ,qB("midBox_qB", "gateStim")
        ,qC("edgeCounter_qC", "gateStim")
        ,qD("edgeCounter_qD", "gateStim")
        ,uStim(std::dynamic_pointer_cast<gateStimBase>(instanceFactory::createInstance(name(), "uStim", "gateStim", "", "clkGate")))
        ,uGate(std::dynamic_pointer_cast<gateGenBase>(instanceFactory::createInstance(name(), "uGate", "gateGen", "", "clkGate")))
        ,uCountA(std::dynamic_pointer_cast<edgeCounterBase>(instanceFactory::createInstance(name(), "uCountA", "edgeCounter", "", "clkGate")))
        ,uMid(std::dynamic_pointer_cast<midBoxBase>(instanceFactory::createInstance(name(), "uMid", "midBox", "", "clkGate")))
        ,uCountC(std::dynamic_pointer_cast<edgeCounterBase>(instanceFactory::createInstance(name(), "uCountC", "edgeCounter", "", "clkGate")))
        ,uCountD(std::dynamic_pointer_cast<edgeCounterBase>(instanceFactory::createInstance(name(), "uCountD", "edgeCounter", "", "clkGate")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    // gated clocks: the gate record each clock reaches through the clock maps
    uCountA->clk_clock.bind(uGate->gclk_clock);
    uMid->clk_clock.bind(uGate->gclk_clock);
    uCountC->clk_clock.bind(uMid->gout_clock);
    // instance to instance connections via channel
    uStim->en(en);
    uGate->en(en);
    uStim->en2(en2);
    uMid->en2(en2);
    uStim->qA(qA);
    uCountA->q(qA);
    uStim->qB(qB);
    uMid->qB(qB);
    uStim->qC(qC);
    uCountC->q(qC);
    uStim->qD(qD);
    uCountD->q(qD);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
