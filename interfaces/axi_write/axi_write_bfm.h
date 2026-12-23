#ifndef AXI_WRITE_BFM_H_
#define AXI_WRITE_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include "axi_write_channel.h"
#include "rdy_vld_src_driver.h"
#include "optionalPayload.h"
#include "bfmContractCheck.h"
#include "q_assert.h"

#include <mutex>
#include <optional>

// The AWUSER, WUSER and BUSER sidebands are optional, so both of each one's
// template arguments sit in the argument tail: the payload type (AWU, WU, BU)
// and the Verilated bridge type (VL_AWUSER_T, VL_WUSER_T, VL_BUSER_T). Each
// user signal is a real interface signal, so the HDL boundary keeps a port for
// it whether or not a payload is bound. When none is, the bridge type defaults
// to the one-bit placeholder the SystemVerilog interface declares and nothing
// ever drives or samples it. id_t is optional too, so the AWID/WID/BID bridge
// type VL_ID_T sits after the USER bridge types, defaulting to the 4-bit
// vector the SystemVerilog interface declares when id_t is left unbound; the
// ID payload type and its bit width sit last, defaulting to _axiIdT and 4.
template<typename VL_ADDR_T, typename VL_DATA_T, typename VL_STRB_T,
typename VL_AWUSER_T = bool, typename VL_WUSER_T = bool, typename VL_BUSER_T = bool, typename VL_ID_T = sc_bv<4>>
struct axi_write_hdl_if: public sc_interface {

    static constexpr unsigned int lenWidth   = 8;
    static constexpr unsigned int sizeWidth  = 3;
    static constexpr unsigned int burstWidth = 2;
    static constexpr unsigned int respWidth = 2;

    sc_signal<VL_ID_T> awid;
    sc_signal<VL_ADDR_T> awaddr;
    sc_signal<sc_bv<lenWidth>> awlen;
    sc_signal<sc_bv<sizeWidth>> awsize;
    sc_signal<sc_bv<burstWidth>> awburst;
    sc_signal<VL_AWUSER_T> awuser;
    sc_signal<bool> awvalid;
    sc_signal<bool> awready;

    sc_signal<VL_ID_T> wid;
    sc_signal<VL_DATA_T> wdata;
    sc_signal<VL_STRB_T> wstrb;
    sc_signal<bool> wlast;
    sc_signal<VL_WUSER_T> wuser;
    sc_signal<bool> wvalid;
    sc_signal<bool> wready;

    sc_signal<VL_ID_T> bid;
    sc_signal<sc_bv<respWidth>> bresp;
    sc_signal<VL_BUSER_T> buser;
    sc_signal<bool> bvalid;
    sc_signal<bool> bready;

};

// Each AXI channel is a rdy_vld channel, and the BFMs keep the exact
// handshake of the rdy_vld BFMs on every one of them. Where the HDL sends,
// the ready pin is driven one time resolution step after a rising edge, once
// the model's zero-time work at that edge is done, from whether the model
// waits to receive, or later in the clock while it is high if the model
// starts to receive then; it is driven after each transfer and on every edge
// while it is low, and lowered on a transfer, so the BFM never takes a beat
// the model has no room for. Where the model sends, the BFM shows the beat
// the model offers on the pins from a point in the clock's high phase and
// reads it at a sample point before the edge the HDL transfers it
// (bfmSameClockAnswer::waitTaken()), so the model's send returns before that
// edge. Either way the BFM holds no beat of its own, except that a W channel
// carrying bursts to a cycle-mode BFM is read a burst at a time, when the
// burst's first beat goes on the pins.
template<typename ADDR_T, typename DATA_T, typename STRB_T, typename VL_ADDR_T, typename VL_DATA_T, typename VL_STRB_T,
         typename VL_AWUSER_T = bool, typename VL_WUSER_T = bool, typename VL_BUSER_T = bool, typename VL_ID_T = sc_bv<4>,
         typename AWU = std::monostate, typename WU = std::monostate, typename BU = std::monostate, typename ID = _axiIdT, unsigned IDW = 4>
class axi_write_src_bfm: public sc_module {

public:

    axi_write_out<ADDR_T, DATA_T, STRB_T, AWU, WU, BU, ID, IDW> if_p;
    sc_port<axi_write_hdl_if<VL_ADDR_T, VL_DATA_T, VL_STRB_T, VL_AWUSER_T, VL_WUSER_T, VL_BUSER_T, VL_ID_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (axi_write_src_bfm);

    axi_write_src_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_awWithdrawn(name(), "HDL lowered AWVALID or changed the AW between an edge with AWREADY low and the next edge", "clock edges", false, true),
        m_wWithdrawn(name(), "HDL lowered WVALID or changed the W beat between an edge with WREADY low and the next edge", "clock edges", false, true) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_aw_thread);
        SC_THREAD(bfm_driver_w_thread);
        SC_THREAD(bfm_driver_b_thread);
        bfmEdgeHub::on(clk, true, [this] { clock_rise(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        m_chnl = dynamic_cast<axi_write_channel<ADDR_T, DATA_T, STRB_T, AWU, WU, BU, ID, IDW> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an axi_write_channel");
        if_p->setCycleTransaction(PORTTYPE_OUT);
        m_b = dynamic_cast<rdy_vld_channel<axiWriteRespSt<BU, ID, IDW>> *>(m_chnl->m_resp_in.get_interface());
        Q_ASSERT_CTX(m_b != nullptr, name(), "axi_write channel does not carry B on a rdy_vld_channel");
        m_b->setExternalEvent(&m_bOffer);
        m_b->setBfmWatched();
        m_aw = dynamic_cast<rdy_vld_channel<awT> *>(m_chnl->m_addr_in.get_interface());
        Q_ASSERT_CTX(m_aw != nullptr, name(), "axi_write channel does not carry AW on a rdy_vld_channel");
        m_w = dynamic_cast<rdy_vld_channel<wT> *>(m_chnl->m_data_in.get_interface());
        Q_ASSERT_CTX(m_w != nullptr, name(), "axi_write channel does not carry W on a rdy_vld_channel");
        m_awDriver.emplace(*m_aw, clk, rst_n, hdl_if_p->awvalid, hdl_if_p->awready, m_clock, m_awWithdrawn, [this](awT &aw_data) {
            aw_data.awid = (ID) hdl_if_p->awid.read().to_uint();
            bfmUnpackFromSig(hdl_if_p->awaddr, aw_data.awaddr);
            aw_data.awlen = (uint8_t) hdl_if_p->awlen.read().to_uint();
            aw_data.awsize = (_axiSizeT) hdl_if_p->awsize.read().to_uint();
            aw_data.awburst = (_axiBurstT) hdl_if_p->awburst.read().to_uint();
            if constexpr (hasOptionalPayload<AWU>) { bfmUnpackFromSig(hdl_if_p->awuser, aw_data.user); }
        });
        m_wDriver.emplace(*m_w, clk, rst_n, hdl_if_p->wvalid, hdl_if_p->wready, m_clock, m_wWithdrawn, [this](wT &w_data) {
            w_data.wid = (ID) hdl_if_p->wid.read().to_uint();
            bfmUnpackFromSig(hdl_if_p->wdata, w_data.wdata);
            bfmUnpackFromSig(hdl_if_p->wstrb, w_data.wstrb);
            w_data.wlast = (bool) hdl_if_p->wlast.read();
            if constexpr (hasOptionalPayload<WU>) { bfmUnpackFromSig(hdl_if_p->wuser, w_data.user); }
        }, [this] { return wReady(); },
            // wReady() needs a read() waiting on the channel this lane drives.
            dynamic_cast<sc_interface *>(m_w) == m_chnl->m_data_out.get_interface(),
            // wReady() falls only when a transfer on the reader's channel
            // lowers its get_rdy(), or when this lane's own beat opens a
            // transaction that waits for its address.
            wOutFell());
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_awWithdrawn.report();
        m_wWithdrawn.report();
    }

    void bfm_driver_aw_thread() {
        bfmClockActive _clkAct(clk);
        wait(SC_ZERO_TIME);
        m_awDriver->waitLiveEdge();
        m_awDriver->run([this](awT &aw_data) {
            {
                std::lock_guard<std::mutex> lock(m_pending_mutex);
                m_pending_w_beats = static_cast<int>(aw_data.awlen) + 1;
                m_pending_w_id = aw_data.awid;
            }
            if_p->sendAddr(aw_data);
        }, [this] { m_awDriver->waitOutReset(); });
    }

    // wready stays low while sendDataCycle would wait for an address, so the
    // HDL holds a W beat that comes before its AW instead of handing over
    // beats this thread cannot take. An AW can use up the address a waiting
    // burst would take without any W transfer, so wready is driven on every
    // edge.
    bool wReady() {
        return m_chnl->m_data_out->get_rdy() && !m_chnl->sendDataCycleWaitsForAddr();
    }

    // The fall event of the channel whose reader wReady() reads, or null when
    // that channel is not a rdy_vld_channel, so the lane keeps polling.
    const sc_event *wOutFell() {
        auto *out = dynamic_cast<rdy_vld_channel<wT> *>(m_chnl->m_data_out.get_interface());
        return out ? &out->readyFellEvent() : nullptr;
    }

    void bfm_driver_w_thread() {
        bfmClockActive _clkAct(clk);
        wait(SC_ZERO_TIME);
        m_wDriver->waitLiveEdge();
        m_wDriver->run([this](wT &w_data) {
            {
                std::lock_guard<std::mutex> lock(m_pending_mutex);
                if (m_pending_w_beats > 0) {
                    --m_pending_w_beats;
                }
            }
            if_p->sendDataCycle(w_data);
        }, [this] {
            m_wDriver->lowerReady();
            // Unblock axi_write_in port_socket waiting on receiveDataCycle.
            int left = 0;
            ID wid;
            {
                std::lock_guard<std::mutex> lock(m_pending_mutex);
                left = m_pending_w_beats;
                wid = m_pending_w_id;
                m_pending_w_beats = 0;
            }
            for (int i = 0; i < left; ++i) {
                wT dummy{};
                dummy.wid = wid;
                dummy.wlast = (i == left - 1);
                if_p->sendDataCycle(dummy);
            }
            m_wDriver->waitOutReset();
        });
    }

    // A response the model sends in reset is taken at once and never driven,
    // and one whose drive point comes in reset is taken there, undriven.
    // One waiting on the pins when reset asserts is dropped: it leaves the
    // pins in the delta after rst_n falls (bfmDrivenBeat), and the next edge
    // takes it.
    void bfm_driver_b_thread() {
        bfmClockActive _clkAct(clk);
        axiWriteRespSt<BU, ID, IDW> b_data;
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this] {
            hdl_if_p->bvalid = 0;
            hdl_if_p->bid = VL_ID_T(0);
            hdl_if_p->bresp = 0;
            if constexpr (hasOptionalPayload<BU>) { hdl_if_p->buser = VL_BUSER_T(0); }
        });
        wait(SC_ZERO_TIME);
        while (true) {
            // The beat just taken leaves the pins one step after its edge.
            beat.lower();
            while (!m_b->offered(b_data)) {
                bfmClockIdle _idle(m_clock.shared());
                wait(m_bOffer);
            }
            if (rst_n.read()) {
                m_clock.waitDrivePoint(clk);
            }
            if (!rst_n.read()) {
                if_p->receiveRespCycle(b_data);
                continue;
            }
            m_clock.driving();
            hdl_if_p->bvalid = 1;
            hdl_if_p->bid = b_data.bid;
            hdl_if_p->bresp = b_data.bresp;
            if constexpr (hasOptionalPayload<BU>) { hdl_if_p->buser = b_data.user.sc_pack(); }
            auto taken = [this] { return !rst_n.read() || hdl_if_p->bready.read(); };
            sc_time sampled;
            const bool certain = m_clock.waitTakenIdle(beat, taken, [] {}, [](uint64_t) {},
                                                       hdl_if_p->bready.value_changed_event(), sampled);
            if_p->receiveRespCycle(b_data);
            if (certain && !m_clock.waitTakenEdge(beat, taken, sampled, m_lowered, hdl_if_p->bready.value_changed_event())) {
                do {
                    beat.heldEdge();
                } while (!taken());
            }
        }
    }

    void clock_rise() {
        m_clock.rose();
        m_awDriver->sampleEdge();
        m_wDriver->sampleEdge();
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    using awT = axiWriteAddressSt<ADDR_T, AWU, ID, IDW>;
    using wT = axiWriteDataSt<DATA_T, STRB_T, WU, ID, IDW>;

    axi_write_channel<ADDR_T, DATA_T, STRB_T, AWU, WU, BU, ID, IDW> * m_chnl = nullptr;
    rdy_vld_channel<axiWriteRespSt<BU, ID, IDW>> * m_b = nullptr;
    rdy_vld_channel<awT> * m_aw = nullptr;
    rdy_vld_channel<wT> * m_w = nullptr;
    std::optional<rdyVldSrcDriver<awT>> m_awDriver;
    std::optional<rdyVldSrcDriver<wT>> m_wDriver;
    sc_event m_bOffer;
    bfmSameClockAnswer m_clock;
    bfmReadyLowered m_lowered;
    bfmContractCheck m_awWithdrawn;
    bfmContractCheck m_wWithdrawn;
    std::mutex m_pending_mutex;
    // The burst of the last AW: W beats still to come, and its ID.
    int m_pending_w_beats = 0;
    ID m_pending_w_id{};

};

template<typename ADDR_T, typename DATA_T, typename STRB_T, typename VL_ADDR_T, typename VL_DATA_T, typename VL_STRB_T,
         typename VL_AWUSER_T = bool, typename VL_WUSER_T = bool, typename VL_BUSER_T = bool, typename VL_ID_T = sc_bv<4>,
         typename AWU = std::monostate, typename WU = std::monostate, typename BU = std::monostate, typename ID = _axiIdT, unsigned IDW = 4>
class axi_write_dst_bfm: public sc_module {

public:

    axi_write_in<ADDR_T, DATA_T, STRB_T, AWU, WU, BU, ID, IDW> if_p;
    sc_port<axi_write_hdl_if<VL_ADDR_T, VL_DATA_T, VL_STRB_T, VL_AWUSER_T, VL_WUSER_T, VL_BUSER_T, VL_ID_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (axi_write_dst_bfm);

    axi_write_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_bWithdrawn(name(), "HDL lowered BVALID or changed the B between an edge with BREADY low and the next edge", "clock edges", false, true) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_aw_thread);
        SC_THREAD(bfm_driver_w_thread);
        SC_THREAD(bfm_driver_b_thread);
        bfmEdgeHub::on(clk, true, [this] { clock_rise(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        m_chnl = dynamic_cast<axi_write_channel<ADDR_T, DATA_T, STRB_T, AWU, WU, BU, ID, IDW> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an axi_write_channel");
        if_p->setCycleTransaction(PORTTYPE_IN);
        m_aw = dynamic_cast<rdy_vld_channel<axiWriteAddressSt<ADDR_T, AWU, ID, IDW>> *>(m_chnl->m_addr_in.get_interface());
        Q_ASSERT_CTX(m_aw != nullptr, name(), "axi_write channel does not carry AW on a rdy_vld_channel");
        m_aw->setExternalEvent(&m_awOffer);
        m_aw->setBfmWatched();
        m_w = dynamic_cast<rdy_vld_channel<axiWriteDataSt<DATA_T, STRB_T, WU, ID, IDW>> *>(m_chnl->m_data_in.get_interface());
        Q_ASSERT_CTX(m_w != nullptr, name(), "axi_write channel does not carry W on a rdy_vld_channel");
        m_w->setExternalEvent(&m_wOffer);
        m_w->setBfmWatched();
        m_b = dynamic_cast<rdy_vld_channel<bT> *>(m_chnl->m_resp_in.get_interface());
        Q_ASSERT_CTX(m_b != nullptr, name(), "axi_write channel does not carry B on a rdy_vld_channel");
        m_bDriver.emplace(*m_b, clk, rst_n, hdl_if_p->bvalid, hdl_if_p->bready, m_clock, m_bWithdrawn, [this](bT &b_data) {
            b_data.bid = (ID) hdl_if_p->bid.read().to_uint();
            b_data.bresp = (_axiResponseT) hdl_if_p->bresp.read().to_uint();
            if constexpr (hasOptionalPayload<BU>) { b_data.user.sc_unpack(hdl_if_p->buser); }
        });
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_bWithdrawn.report();
    }

    // A reset takes the AW off the pins until the first edge out of it
    // (bfmDrivenBeat).
    void bfm_driver_aw_thread() {
        bfmClockActive _clkAct(clk);
        axiWriteAddressSt<ADDR_T, AWU, ID, IDW> aw_data;
        const VL_ID_T zeroId(0);
        const VL_ADDR_T zeroAddr(0);
        VL_ADDR_T packAddr(0);
        const VL_AWUSER_T zeroAwuser(0);
        VL_AWUSER_T packAwuser(0);
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this, &zeroId, &zeroAddr, &zeroAwuser] {
            (void)zeroAwuser;
            hdl_if_p->awvalid = 0;
            hdl_if_p->awid = zeroId;
            hdl_if_p->awaddr = zeroAddr;
            hdl_if_p->awlen = 0;
            hdl_if_p->awsize = 0;
            hdl_if_p->awburst = 0;
            if constexpr (hasOptionalPayload<AWU>) { hdl_if_p->awuser = zeroAwuser; }
        }, [this, &aw_data, &packAddr, &packAwuser] {
            (void)packAwuser;
            hdl_if_p->awvalid = 1;
            hdl_if_p->awid = aw_data.awid;
            bfmPackToSig(hdl_if_p->awaddr, packAddr, aw_data.awaddr);
            hdl_if_p->awlen = aw_data.awlen;
            hdl_if_p->awsize = aw_data.awsize;
            hdl_if_p->awburst = aw_data.awburst;
            if constexpr (hasOptionalPayload<AWU>) { bfmPackToSig(hdl_if_p->awuser, packAwuser, aw_data.user); }
        });
        wait(SC_ZERO_TIME);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        while (true) {
            // The beat just taken leaves the pins one step after its edge.
            beat.lower();
            while (!m_aw->offered(aw_data)) {
                bfmClockIdle _idle(m_clock.shared());
                wait(m_awOffer);
            }
            beat.raise();
            auto awready = [this] { return hdl_if_p->awready.read(); };
            sc_time sampled;
            const bool certain = m_clock.waitTakenIdle(beat, awready, [] {}, [](uint64_t) {},
                                                       hdl_if_p->awready.value_changed_event(), sampled);
            if_p->receiveAddr(aw_data);
            if (certain && !m_clock.waitTakenEdge(beat, awready, sampled, m_lowered, hdl_if_p->awready.value_changed_event())) {
                do {
                    beat.heldEdge();
                } while (!awready());
            }
        }
    }

    // A reset takes the W beat off the pins until the first edge out of it
    // (bfmDrivenBeat).
    void bfm_driver_w_thread() {
        bfmClockActive _clkAct(clk);
        axiWriteDataSt<DATA_T, STRB_T, WU, ID, IDW> w_data;
        const VL_ID_T zeroId(0);
        const VL_DATA_T zeroData(0);
        VL_DATA_T packData(0);
        const VL_STRB_T zeroStrb(0);
        VL_STRB_T packStrb(0);
        const VL_WUSER_T zeroWuser(0);
        VL_WUSER_T packWuser(0);
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this, &zeroId, &zeroData, &zeroStrb, &zeroWuser] {
            (void)zeroWuser;
            hdl_if_p->wvalid = 0;
            hdl_if_p->wid = zeroId;
            hdl_if_p->wdata = zeroData;
            hdl_if_p->wstrb = zeroStrb;
            hdl_if_p->wlast = 0;
            if constexpr (hasOptionalPayload<WU>) { hdl_if_p->wuser = zeroWuser; }
        }, [this, &w_data, &packData, &packStrb, &packWuser] {
            (void)packWuser;
            hdl_if_p->wvalid = 1;
            hdl_if_p->wid = w_data.wid;
            bfmPackToSig(hdl_if_p->wdata, packData, w_data.wdata);
            bfmPackToSig(hdl_if_p->wstrb, packStrb, w_data.wstrb);
            hdl_if_p->wlast = w_data.wlast;
            if constexpr (hasOptionalPayload<WU>) { bfmPackToSig(hdl_if_p->wuser, packWuser, w_data.user); }
        });
        wait(SC_ZERO_TIME);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        while (true) {
            // The beat just taken leaves the pins one step after its edge.
            beat.lower();
            const bool bursts = m_w->isMultiCycle();
            if (bursts) {
                bfmClockIdle _idle(m_clock.shared());
                if_p->receiveDataCycle(w_data);
            } else {
                while (!m_w->offered(w_data)) {
                    bfmClockIdle _idle(m_clock.shared());
                    wait(m_wOffer);
                }
            }
            beat.raise();
            if (bursts) {
                do {
                    beat.heldEdge();
                } while (!hdl_if_p->wready);
                continue;
            }
            auto wready = [this] { return hdl_if_p->wready.read(); };
            sc_time sampled;
            const bool certain = m_clock.waitTakenIdle(beat, wready, [] {}, [](uint64_t) {},
                                                       hdl_if_p->wready.value_changed_event(), sampled);
            if_p->receiveDataCycle(w_data);
            if (certain && !m_clock.waitTakenEdge(beat, wready, sampled, m_lowered, hdl_if_p->wready.value_changed_event())) {
                do {
                    beat.heldEdge();
                } while (!wready());
            }
        }
    }

    void bfm_driver_b_thread() {
        bfmClockActive _clkAct(clk);
        wait(SC_ZERO_TIME);
        m_bDriver->waitLiveEdge();
        m_bDriver->run([this](bT &b_data) { if_p->sendRespCycle(b_data); }, nullptr);
    }

    void clock_rise() {
        m_clock.rose();
        m_bDriver->sampleEdge();
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    using bT = axiWriteRespSt<BU, ID, IDW>;

    axi_write_channel<ADDR_T, DATA_T, STRB_T, AWU, WU, BU, ID, IDW> * m_chnl = nullptr;
    rdy_vld_channel<axiWriteAddressSt<ADDR_T, AWU, ID, IDW>> * m_aw = nullptr;
    rdy_vld_channel<axiWriteDataSt<DATA_T, STRB_T, WU, ID, IDW>> * m_w = nullptr;
    rdy_vld_channel<bT> * m_b = nullptr;
    std::optional<rdyVldSrcDriver<bT>> m_bDriver;
    sc_event m_awOffer;
    sc_event m_wOffer;
    bfmSameClockAnswer m_clock;
    bfmReadyLowered m_lowered;
    bfmContractCheck m_bWithdrawn;

};

#endif /* AXI_WRITE_BFM_H_ */
