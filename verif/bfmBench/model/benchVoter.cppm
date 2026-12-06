//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=benchVoter --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include <vector>
#include "bfmBenchLanes.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_benchVoter.block;
import bfmBench_benchVoter.base;
import bfmBench_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import a2c.endOfTest;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBench_bfmBenchTypes_ns;
export SC_MODULE(benchVoter), public blockBase, public benchVoterBase
{
private:

public:

    benchVoter(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~benchVoter() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    // Every done port the block has, whatever interface type's bench it
    // serves, found among the block's child objects.
    std::vector<push_ack_in<doneSt> *> m_ports;
    unsigned m_reported = 0;
    sc_event m_report;
    void collect(push_ack_in<doneSt> *port);
    void vote(void);
    void end_of_elaboration(void) override;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(benchVoter);

// === Block factory registration (benchVoter) ===
void register_benchVoter_variants() {
    instanceFactory::registerBlock("benchVoter_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<benchVoter>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _benchVoter_registered = (register_benchVoter_variants(), 0);
} // namespace
// === End block factory registration ===

benchVoter::benchVoter(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("benchVoter", name(), bbMode)
        ,benchVoterBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(vote);
}

// Found here, once every child object is complete.
void benchVoter::end_of_elaboration(void)
{
    for (sc_object *child : get_child_objects()) {
        if (auto *port = dynamic_cast<push_ack_in<doneSt> *>(child)) {
            m_ports.push_back(port);
            sc_spawn([this, port]() { collect(port); }, sc_gen_unique_name("collect", false));
        }
    }
}

// Takes one endpoint's report. Each endpoint reports once, after all its
// lanes have moved n transfers, so a second report or a short count is a fault.
void benchVoter::collect(push_ack_in<doneSt> *port)
{
    doneSt d;
    (*port)->pushReceive(d);
    (*port)->ack();
    const uint64_t expected = bfmBenchGen::LANES * bfmBenchGen::transfers();
    log_.logPrint(std::format("DONE {} pass {} xfers {}", port->basename(), (unsigned)d.pass, (uint64_t)d.xfers), LOG_ALWAYS);
    if (!d.pass) {
        bfmBenchGen::benchError(log_, std::format("{} reported a failed check", port->basename()));
    }
    if (d.xfers != expected) {
        bfmBenchGen::benchError(log_, std::format("{} reported {} transfers, expected {}", port->basename(), (uint64_t)d.xfers, expected));
    }
    m_reported++;
    m_report.notify();
    (*port)->pushReceive(d);
    bfmBenchGen::benchError(log_, std::format("{} reported done twice", port->basename()));
}

// Ends the run once every endpoint has reported. A report that never comes
// leaves the vote open, and the run ends on --scTimeLimit or the watchdog
// with "Premature end of test detected".
void benchVoter::vote(void)
{
    endOfTest eot(true);
    while (m_reported < m_ports.size()) {
        wait(m_report);
    }
    eot.setEndOfTest(true);
}
