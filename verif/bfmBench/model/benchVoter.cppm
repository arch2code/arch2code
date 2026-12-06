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
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_benchVoter.block;
import bfmBench_benchVoter.base;
import bfmBench_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import a2c.endOfTest;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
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
    unsigned m_ran = 0;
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

// Found here, once every child object is complete. Each spawn adds a child,
// so the loop walks a copy of the list.
void benchVoter::end_of_elaboration(void)
{
    const std::vector<sc_object *> children = get_child_objects();
    for (sc_object *child : children) {
        if (auto *port = dynamic_cast<push_ack_in<doneSt> *>(child)) {
            m_ports.push_back(port);
            sc_spawn([this, port]() { collect(port); }, sc_gen_unique_name("collect", false));
        }
    }
}

// Takes one endpoint's report: after its lanes have moved their transfers, or
// at once with ran 0 when +bench= did not select its bench. An endpoint
// reports again only when a check fails after it reported a pass, so a second
// report, logged with its pass value, fails the run as a late failure.
void benchVoter::collect(push_ack_in<doneSt> *port)
{
    doneSt d;
    (*port)->pushReceive(d);
    (*port)->ack();
    log_.logPrint(std::format("DONE {} pass {} ran {}", port->name(), (unsigned)d.pass, (unsigned)d.ran), LOG_ALWAYS);
    if (d.ran) {
        m_ran++;
        if (!d.pass) {
            bfmBench::benchError(log_, std::format("{} reported a failed check", port->name()));
        }
    }
    m_reported++;
    m_report.notify();
    (*port)->pushReceive(d);
    bfmBench::benchError(log_, std::format("{} reported done twice, the second time with pass {}", port->name(),
                                           (unsigned)d.pass));
}

// Ends the run BENCH_DRAIN_NS after the last report, so a beat sent past the
// n-th still reaches a receiver that fails on it. A report that never comes
// leaves the vote open, and the run ends on --scTimeLimit with "Premature end
// of test detected". +delayed and --delay must come together: +delayed tells
// the bench's checks that the run is delayed.
void benchVoter::vote(void)
{
    endOfTest eot(true);
    bool delayArg = false;
    for (int i = 1; i < sc_argc(); i++) {
        const std::string arg = sc_argv()[i];
        delayArg = delayArg || arg == "--delay" || arg.rfind("--delay=", 0) == 0;
    }
    if (delayArg != bfmBench::plusargSet("delayed")) {
        bfmBench::benchError(log_, "+delayed and --delay must be given together");
    }
    while (m_reported < m_ports.size()) {
        wait(m_report);
    }
    if (m_ran == 0) {
        bfmBench::benchError(log_, "no endpoint ran: +bench= names no bench");
    }
    wait(BENCH_DRAIN_NS, SC_NS);
    eot.setEndOfTest(true);
}
