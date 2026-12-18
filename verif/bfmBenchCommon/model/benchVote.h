#ifndef BENCHVOTE_H_
#define BENCHVOTE_H_

// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// The end-of-test vote every bench's voter block runs over the done reports
// of its endpoints. Include after bfmBenchShared.h, in a module that imports
// a2c.endOfTest. The block calls findPorts() from end_of_elaboration() and
// run() from an SC_THREAD.

namespace bfmBench {

class benchVote {
public:
    explicit benchVote(logBlock &log) : m_log(log) {}

    // Every done port the block has, whatever bench it serves, found among
    // its child objects once they are complete. Each spawn adds a child, so
    // the loop walks a copy of the list.
    void findPorts(sc_object &block)
    {
        const std::vector<sc_object *> children = block.get_child_objects();
        for (sc_object *child : children) {
            if (auto *port = dynamic_cast<push_ack_in<doneSt> *>(child)) {
                m_ports.push_back(port);
                sc_spawn([this, port]() { collect(port); }, sc_gen_unique_name("collect", false));
            }
        }
    }

    // Ends the run BENCH_DRAIN_NS after the last report, so a transfer sent
    // past the n-th still reaches a receiver that fails on it. A report that
    // never comes leaves the vote open, and the run ends on --scTimeLimit
    // with "Premature end of test detected". +delayed and --delay must come
    // together: +delayed tells the bench's checks that the run is delayed.
    void run(void)
    {
        endOfTest eot(true);
        bool delayArg = false;
        for (int i = 1; i < sc_argc(); i++) {
            const std::string arg = sc_argv()[i];
            delayArg = delayArg || arg == "--delay" || arg.rfind("--delay=", 0) == 0;
        }
        if (delayArg != plusargSet("delayed")) {
            benchError(m_log, "+delayed and --delay must be given together");
        }
        while (m_reported < m_ports.size()) {
            wait(m_report);
        }
        if (m_ran == 0) {
            benchError(m_log, "no endpoint ran: +bench= names no bench");
        }
        wait(BENCH_DRAIN_NS, SC_NS);
        eot.setEndOfTest(true);
    }

private:
    // Takes one endpoint's report: after its lanes have moved their
    // transfers, or at once with ran 0 when +bench= did not select its bench.
    // An endpoint reports again only when a check fails after it reported a
    // pass, so a second report, logged with its pass value, fails the run as
    // a late failure.
    void collect(push_ack_in<doneSt> *port)
    {
        doneSt d;
        (*port)->pushReceive(d);
        (*port)->ack();
        m_log.logPrint(std::format("DONE {} pass {} ran {}", port->name(), (unsigned)d.pass, (unsigned)d.ran),
                       LOG_ALWAYS);
        if (d.ran) {
            m_ran++;
            if (!d.pass) {
                benchError(m_log, std::format("{} reported a failed check", port->name()));
            }
        }
        m_reported++;
        m_report.notify();
        (*port)->pushReceive(d);
        benchError(m_log, std::format("{} reported done twice, the second time with pass {}", port->name(),
                                      (unsigned)d.pass));
    }

    logBlock &m_log;
    std::vector<push_ack_in<doneSt> *> m_ports;
    unsigned m_reported = 0;
    unsigned m_ran = 0;
    sc_event m_report;
};

} // namespace bfmBench

// DPI import of the bench RTL's SVA checks (rtl/bfmBenchShared.svh). The first
// failure fails the run and stops it, so the run ends at the same point on
// Verilator and Xcelium. The latch drops every later failure, those in the
// same timestep included. A non-inline definition: only the bench's voter may
// include this header, once per binary.
extern "C" void benchAssertFail(const char *msg)
{
    static bool failed = false;
    if (!failed) {
        failed = true;
        static logBlock log("benchAssert");
        bfmBench::benchError(log, msg);
        // Not Q_ASSERT: it forces end of test, and final() then drops the
        // "Premature end of test" lines every row pins.
        sc_stop();
    }
}

#endif // BENCHVOTE_H_
