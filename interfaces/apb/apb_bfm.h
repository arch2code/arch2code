#ifndef APB_BFM_H_
#define APB_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include "apb_channel.h"
#include "socketObserve.h"
#include "bfmContractCheck.h"
#include "a2cEnv.h"

#include <algorithm>
#include <cstdint>
#include <string>
#include <tuple>
#include <utility>

template<typename VL_ADDR_T, typename VL_DATA_T>
struct apb_hdl_if: public sc_interface {
    sc_signal<VL_ADDR_T> paddr;
    sc_signal<bool> psel;
    sc_signal<bool> penable;
    sc_signal<bool> pwrite;
    sc_signal<VL_DATA_T> pwdata;
    sc_signal<bool> pready;
    sc_signal<VL_DATA_T> prdata;
    sc_signal<bool> pslverr;
};

template<typename ADDR_T, typename DATA_T, typename VL_ADDR_T, typename VL_DATA_T>
class apb_src_bfm: public sc_module {

public:

    apb_out<ADDR_T, DATA_T> if_p;
    sc_port<apb_hdl_if<VL_ADDR_T, VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (apb_src_bfm);

    apb_src_bfm(sc_module_name modulename) : m_held(name(), rst_n) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::on(clk, true, [this] { request_monitor(); });
    }

    virtual void end_of_simulation() {
        m_held.check_.report();
    }

    // The BFM takes each transfer at the edge that samples its setup phase,
    // when APB has fixed the address, direction and write data, so a model
    // that answers in zero time completes it in the first access phase, as a
    // slave with no wait states does. Reads and writes both wait for the
    // model's complete(), so PREADY carries the model's PSLVERR and the BFM
    // holds no write of its own.
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        hdl_if_p->pslverr = false;
        hdl_if_p->pready = false;
        hdl_if_p->prdata = m_zeroData;
        do { wait(clk.posedge_event()); } while (!rst_n);
        // While the BFM was in an abandoned call, the HDL may have passed
        // the setup phase of its next transfer, so an access phase starts one.
        bool afterAbandon = false;
        const sc_event_or_list idleEv =
            hdl_if_p->psel.value_changed_event() | hdl_if_p->penable.value_changed_event() |
            rst_n.value_changed_event();
        while (true) {
            // Only an edge out of reset that samples a setup phase starts a
            // transfer.
            if (!(rst_n && hdl_if_p->psel && (!hdl_if_p->penable || afterAbandon))) {
                // The edge reads the pins as they were before it, so a change
                // waits for the next edge; one in the edge's own delta is
                // read at once. A2C_BFM_POLL=1 keeps the polling loop.
                static const bool poll = a2cEnvOn("A2C_BFM_POLL");
                if (!poll) {
                    {
                        bfmClockIdle _idle(m_clock.shared());
                        wait(idleEv);
                    }
                    if (clk.posedge()) {
                        continue;
                    }
                }
                wait(clk.posedge_event());
                continue;
            }
            afterAbandon = false;
            ADDR_T addr;
            DATA_T data;
            const bool is_write = hdl_if_p->pwrite;
            bfmUnpackFromSig(hdl_if_p->paddr, addr);
            if( is_write ) {
                bfmUnpackFromSig(hdl_if_p->pwdata, data);
            }
            m_clock.rose();
            m_held.take(pins());
            m_held.inCall_ = true;
            const bool slverr = if_p->requestWithResponse(is_write, addr, data);
            // The transfer must stay up on an edge that passes while the BFM
            // waits for its drive point, so the check runs until then.
            m_clock.waitDrivePoint(clk);
            m_held.inCall_ = false;
            // A reset during the call abandoned the transfer, so the HDL gets
            // no PREADY for it.
            if (m_held.abandoned_ || !rst_n) {
                afterAbandon = true;
                wait(clk.posedge_event());
                continue;
            }
            m_clock.driving();
            hdl_if_p->pready = true;
            hdl_if_p->pslverr = slverr;
            if( !is_write ) {
                bfmPackToSig(hdl_if_p->prdata, m_packData, data);
            }
            waitEdge();
            m_clock.leaveRise(clk);
            hdl_if_p->pslverr = false;
            hdl_if_p->pready = false;
            hdl_if_p->prdata = m_zeroData;
            wait(clk.posedge_event());
        }
    }

    void request_monitor() {
        m_clock.rose();
        if (!m_held.inCall_) {
            return;
        }
        if (rst_n) {
            // pins() builds the request's values, so they are built only on
            // the edges bfmHeldRequest::monitor() would check.
            if (m_held.holding()) {
                m_held.check(selected(), pins());
            }
        } else {
            m_held.reset();
        }
    }

private:

    // PWDATA carries nothing on a read, so a read compares it as zero.
    using pinsT = std::tuple<typename bfmPinSnap<VL_ADDR_T>::type, bool, typename bfmPinSnap<VL_DATA_T>::type>;
    pinsT pins() const {
        const bool is_write = hdl_if_p->pwrite;
        return {bfmPinSnap<VL_ADDR_T>::read(hdl_if_p->paddr), is_write,
                is_write ? bfmPinSnap<VL_DATA_T>::read(hdl_if_p->pwdata) : bfmPinSnap<VL_DATA_T>::zero()};
    }
    // APB holds PSEL from the setup phase, and PSEL and PENABLE from the
    // access phase, to the edge that completes the transfer. Every edge the
    // check sees comes after the setup phase, so both must be high there.
    bool selected() const { return hdl_if_p->psel && hdl_if_p->penable; }
    // Returns at the edge that completes the transfer, or as soon as a reset
    // asserts before it, which abandons the transfer; the driver then drops
    // PREADY, PSLVERR and PRDATA at once.
    void waitEdge() {
        wait(clk.posedge_event() | rst_n.negedge_event());
        if (!clk.posedge()) {
            return;
        }
        m_clock.rose();
        if (rst_n) {
            m_held.check(selected(), pins());
        }
    }
    bfmHeldRequest<pinsT> m_held;
    // Holds the last rising edge, seen by the driver or, while the driver is
    // in the model's call, by request_monitor(), and when the BFM last drove
    // PREADY, for bfmPreconditionBreak(). An answer the model gives while the
    // clock is high goes on the pins at once, so the transfer completes at
    // the next edge, as with a slave whose PREADY follows its own answer.
    bfmSameClockAnswer m_clock;
    VL_DATA_T m_zeroData = VL_DATA_T(0);
    VL_DATA_T m_packData = VL_DATA_T(0);

};

template<typename ADDR_T, typename DATA_T, typename VL_ADDR_T, typename VL_DATA_T>
class apb_dst_bfm: public sc_module {

public:

    apb_in<ADDR_T, DATA_T> if_p;
    sc_port<apb_hdl_if<VL_ADDR_T, VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    // When set (e.g. "cpu_apb_reg"), emit pin-accurate RESP observe with wait_cycles.
    std::string observe_ifc;

    SC_HAS_PROCESS (apb_dst_bfm);

    apb_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_responseChanged(name(), "HDL changed read data or PSLVERR after the sample point where the model received it"),
        m_complete([this] { complete(); }) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::onClockOnly(clk, true, [this] { edge_monitor(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        m_chnl = dynamic_cast<apb_channel<ADDR_T, DATA_T> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an apb_channel");
        if_p->setExternalEvent(&m_offer);
        m_chnl->setHdlCompleter();
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_responseChanged.report();
    }

    // A request stays the model's until the HDL completes it. The BFM shows
    // the offered request on the pins and takes it with reqReceive() at a
    // sample point of the access phase whose closing edge PREADY completes
    // (bfmSameClockAnswer::waitTaken()), so a posted write holds the model's
    // next request() as the RTL's single APB transfer would, and the BFM
    // holds no write of its own. A reset takes the transfer off the pins, and
    // the BFM starts it again from its setup phase one step after the first
    // edge out of the reset (bfmDrivenBeat).
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this] { idle(); }, [this] { setupAccess(); });
        auto ready = [this] { return hdl_if_p->pready.read(); };
        while (true) {
            while (!m_chnl->offered(m_isWrite, m_addr, m_data)) {
                bfmClockIdle _idle(m_clock.shared());
                wait(m_offer);
            }
            beat.raise();
            // Count access-phase cycles where the slave holds PREADY low (wait states).
            // A reset starts the transfer again, and the count with it.
            uint32_t wait_cycles = 0;
            unsigned redrives = beat.redrives();
            auto restart = [&] {
                if (beat.redrives() != redrives) {
                    redrives = beat.redrives();
                    wait_cycles = 0;
                }
            };
            sc_time sampled;
            const bool certain = m_clock.waitTakenIdle(beat, ready, [this, &wait_cycles, &restart] {
                restart();
                if (!hdl_if_p->pready && wait_cycles < 255u) {
                    ++wait_cycles;
                }
            }, [&wait_cycles, &restart](uint64_t n) {
                // A reset redrive during the idle wait starts the count again,
                // as the per-edge callback does.
                restart();
                wait_cycles = static_cast<uint32_t>(std::min<uint64_t>(255u, wait_cycles + n));
            }, hdl_if_p->pready.value_changed_event(), sampled);
            restart();
            m_slverr = hdl_if_p->pslverr;
            if ( !m_isWrite ) {
                bfmUnpackFromSig(hdl_if_p->prdata, m_data);
            }
            m_responseChanged.sample(response());
            m_complete.start(!m_chnl->hasActiveDelay());
            if (certain) {
                if (m_clock.waitTakenEdge(beat, ready, sampled, m_lowered, hdl_if_p->pready.value_changed_event())) {
                    if (rst_n.read()) {
                        m_responseChanged.check(&m_clock, response());
                    }
                } else {
                    do {
                        beat.heldEdge();
                    } while (!ready());
                }
            }
            // The transfer leaves the pins one step after its completing edge.
            beat.lower();
            m_complete.waitDone();

            if (!observe_ifc.empty()) {
                const uint32_t addr_u = static_cast<uint32_t>(m_addr._getAddress());
                const uint32_t data_u = static_cast<uint32_t>(m_data._getData());
                socket_observe_apb_resp(observe_ifc, m_isWrite, addr_u, data_u,
                                        static_cast<uint8_t>(wait_cycles), true, m_slverr);
            }
        }
    }

    void edge_monitor() {
        m_clock.rose();
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    // The setup phase, then the access phase from one step after the setup
    // edge. A reset in the setup clock idles the pins, and the setup phase
    // starts again one step after the first edge out of the reset.
    void setupAccess() {
        if (!m_setupEvBuilt) {
            m_setupEv |= clk.posedge_event();
            m_setupEv |= rst_n.negedge_event();
            m_setupEvBuilt = true;
        }
        while (true) {
            hdl_if_p->psel = true;
            bfmPackToSig(hdl_if_p->paddr, m_packAddr, m_addr);
            if ( m_isWrite ) {
                hdl_if_p->pwrite = true;
                bfmPackToSig(hdl_if_p->pwdata, m_packData, m_data);
            }
            do {
                wait(m_setupEv);
            } while (rst_n && !clk.posedge());
            if (rst_n) {
                m_clock.rose();
                m_clock.leaveRise(clk);
                hdl_if_p->penable = true;
                return;
            }
            idle();
            bfmDriveOutOfReset(m_clock, clk, rst_n);
            m_clock.driving();
        }
    }

    void idle() {
        hdl_if_p->penable = false;
        hdl_if_p->psel = false;
        hdl_if_p->paddr = m_zeroAddr;
        hdl_if_p->pwrite = false;
        hdl_if_p->pwdata = m_zeroData;
    }

    // The response the model takes: PRDATA on a read, which a write ignores,
    // and PSLVERR on both.
    using respT = std::pair<typename bfmPinSnap<VL_DATA_T>::type, bool>;
    respT response() const {
        return {m_isWrite ? bfmPinSnap<VL_DATA_T>::zero() : bfmPinSnap<VL_DATA_T>::read(hdl_if_p->prdata),
                hdl_if_p->pslverr.read()};
    }

    // Runs on the completer's thread, after the RTL has completed the
    // transfer, so the channel takes no timed delay here (setHdlCompleter()).
    void complete() {
        ADDR_T takenAddr;
        DATA_T takenData;
        bool takenWrite;
        if_p->reqReceive(takenWrite, takenAddr, takenData);
        if_p->complete(m_data, m_slverr);
    }

    apb_channel<ADDR_T, DATA_T> *m_chnl = nullptr;
    sc_event m_offer;
    ADDR_T m_addr;
    DATA_T m_data;
    bool m_isWrite = false;
    bool m_slverr = false;
    bfmSameClockAnswer m_clock;
    bfmReadyLowered m_lowered;
    bfmReadDataChanged<respT> m_responseChanged;
    bfmCompleter m_complete;
    sc_event_or_list m_setupEv;
    bool m_setupEvBuilt = false;
    VL_ADDR_T m_zeroAddr = VL_ADDR_T(0);
    VL_DATA_T m_zeroData = VL_DATA_T(0);
    VL_ADDR_T m_packAddr = VL_ADDR_T(0);
    VL_DATA_T m_packData = VL_DATA_T(0);

};

#endif /* APB_BFM_H_ */
