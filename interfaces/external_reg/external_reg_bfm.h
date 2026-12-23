#ifndef EXTERNAL_REG_BFM_H_
#define EXTERNAL_REG_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include "bfmContractCheck.h"
#include "external_reg_channel.h"
#include "q_assert.h"
#include <format>

template<typename VL_DATA_T>
struct external_reg_hdl_if: public sc_interface {
    sc_signal<VL_DATA_T> wdata;
    sc_signal<VL_DATA_T> rdata;
    sc_signal<sc_bv<2>>  write;
};

// HDL is external_reg src (drives write/wdata, samples rdata) — e.g. Verilated regs.
template<typename DATA_T, typename VL_DATA_T>
class external_reg_src_bfm: public sc_module {

public:

    external_reg_out<DATA_T> if_p;
    sc_port<external_reg_hdl_if<VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;
    bfmClockEdge m_edge{"clk_edge"};

    SC_HAS_PROCESS (external_reg_src_bfm);

    external_reg_src_bfm(sc_module_name modulename) {
        m_edge.clk(clk);
        bfmClocks::add(if_p, clk);
        SC_THREAD(bfm_driver_thread);
        SC_THREAD(mirror_watch_thread);
        SC_METHOD(drive_rdata);
        sensitive << m_driveRdata;
        dont_initialize();
    }

    // rdata follows the TLM architectural mirror out of reset. The model
    // answers a strobe after the edge that carries it, so rdata also follows
    // each mirror change, and the RTL samples the new value on the next edge.
    // The thread samples the write strobe at the edge, so rdata it sets in a
    // rising edge's timestep reaches the pin one step later (setRdata()).
    void bfm_driver_thread() {
        setRdata(VL_DATA_T(0));
        bool live = false;
        while (true) {
            wait(clk.posedge_event() | mirror_changed);
            if (!clk.posedge()) {
                // A mirror change in an edge's timestep reaches the RTL at
                // the next edge. waitChange() may wake at a rising edge,
                // which is then handled here.
                m_edge.waitChange();
            }
            if (clk.posedge()) {
                live = rst_n;
                if (!live) {
                    setRdata(VL_DATA_T(0));
                    continue;
                }
            }
            if (!live) {
                continue;
            }

            DATA_T rdata = if_p->readNonBlocking();
            setRdata(rdata.sc_pack());

            // Forward a one-cycle HDL write strobe into the TLM command path.
            if (clk.posedge() && hdl_if_p->write.read().or_reduce()) {
                DATA_T wdata;
                wdata.sc_unpack(hdl_if_p->wdata);
                const sc_time start = sc_time_stamp();
                if_p->reg_write_cmd(wdata);
                Q_ASSERT(sc_time_stamp() == start,
                         std::format("external_reg has fixed timing: the owner must complete a write in the time step "
                                     "of its strobe, but it took {}, and the BFM samples no strobe while it waits",
                                     (sc_time_stamp() - start).to_string()));
                // The owner published before it completed the write. A mirror
                // change made while this thread waited woke no one.
                setRdata(if_p->readNonBlocking().sc_pack());
            }
        }
    }

    void mirror_watch_thread() {
        while (true) {
            if_p->wait_mirror();
            mirror_changed.notify(SC_ZERO_TIME);
        }
    }

private:
    // Only the method writes the pin. In a rising edge's timestep it writes
    // one step later, else at once. A later value replaces a pending one.
    void setRdata(const VL_DATA_T &value) {
        m_rdata = value;
        m_driveRdata.cancel();
        if (m_edge.inRise()) {
            m_driveRdata.notify(sc_get_time_resolution());
        } else {
            m_driveRdata.notify();
        }
    }

    void drive_rdata() {
        hdl_if_p->rdata = m_rdata;
    }

    sc_event mirror_changed;
    sc_event m_driveRdata;
    VL_DATA_T m_rdata{};

};

// HDL is external_reg dst (samples write/wdata, drives rdata) — e.g. Verilated dma_engine.
// SystemC regs use reg_write_cmd(); this BFM read()s those and pulses HDL.
// Architectural APB image is updated only via update_mirror (from HDL rdata).
template<typename DATA_T, typename VL_DATA_T>
class external_reg_dst_bfm: public sc_module {

public:

    external_reg_in<DATA_T> if_p;
    sc_port<external_reg_hdl_if<VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (external_reg_dst_bfm);

    external_reg_dst_bfm(sc_module_name modulename) {
        bfmClocks::add(if_p, clk);
        SC_THREAD(write_driver_thread);
        SC_THREAD(rdata_monitor_thread);
        SC_METHOD(clock_rise);
        sensitive << clk.pos();
        dont_initialize();
        SC_METHOD(clock_fall);
        sensitive << clk.neg();
        dont_initialize();
    }

    // Each reg_write_cmd() → one-cycle HDL write strobe. The thread returns to
    // read(), which completes the command, only after it has published the
    // rdata the strobe produced, so the firmware write completes after the RTL
    // has taken it. rdata is read at the offer point of the strobe edge's
    // clock: an owner may drive it some time after the edge, as the UVM
    // responder does 100 ps after it. The next command still goes on the pins
    // before the following edge, one strobe per clock. update_mirror does not
    // notify read(), so rdata publishes never re-enter here.
    void write_driver_thread() {
        hdl_if_p->write = 0;
        hdl_if_p->wdata = VL_DATA_T(0);
        while (true) {
            DATA_T data;
            if_p->read(data);
            // The strobe goes on the pins at the drive point of a handshake
            // BFM's answer. The BFM drives no strobe in reset, so a write
            // issued then goes on them one step after the first rising edge
            // out of reset.
            m_clock.waitDrivePoint(clk);
            bfmDriveOutOfReset(m_clock, clk, rst_n);

            hdl_if_p->wdata = data.sc_pack();
            hdl_if_p->write = 1; // non-zero strobe; RTL uses |write
            wait(clk.posedge_event());
            m_clock.rose();
            m_clock.leaveRise(clk);
            hdl_if_p->write = 0;
            m_clock.waitOfferPointInClock(clk);

            DATA_T rdata;
            rdata.sc_unpack(hdl_if_p->rdata);
            if_p->update_mirror(rdata);
        }
    }

    // HDL rdata → TLM mirror so APB readNonBlocking() sees live STATUS/etc.
    // Registered rdata changes on a write's edge, so the mirror follows it on
    // the next.
    void rdata_monitor_thread() {
        DATA_T last{};
        bool have_last = false;
        while (!rst_n) {
            wait(clk.posedge_event());
        }
        while (true) {
            wait(clk.posedge_event());
            if (!rst_n) {
                have_last = false;
                continue;
            }

            DATA_T data;
            data.sc_unpack(hdl_if_p->rdata);
            if (!have_last || !(data == last)) {
                if_p->update_mirror(data);
                last = data;
                have_last = true;
            }
        }
    }

    void clock_rise() {
        m_clock.rose();
    }

    void clock_fall() {
        m_clock.fell();
    }

    bfmSameClockAnswer m_clock;

};

#endif /* EXTERNAL_REG_BFM_H_ */
