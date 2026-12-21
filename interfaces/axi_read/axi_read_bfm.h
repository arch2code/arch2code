#ifndef AXI_READ_BFM_H_
#define AXI_READ_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmClockEdge.h"
#include "axi_read_channel.h"
#include "rdy_vld_src_driver.h"
#include "optionalPayload.h"
#include "bfmContractCheck.h"
#include "q_assert.h"

#include <optional>

// The ARUSER and RUSER sidebands are optional, so both of each one's template
// arguments sit in the argument tail: the payload type (ARU, RU) and the
// Verilated bridge type (VL_ARUSER_T, VL_RUSER_T). Each user signal is a real
// interface signal, so the HDL boundary keeps a port for it whether or not a
// payload is bound. When none is, the bridge type defaults to the one-bit
// placeholder the SystemVerilog interface declares and nothing ever drives or
// samples it. id_t is optional too, so the ARID/RID bridge type VL_ID_T sits
// after the USER bridge types, defaulting to the 4-bit vector the SystemVerilog
// interface declares when id_t is left unbound; the ID payload type and its
// bit width sit last, defaulting to _axiIdT and 4.
template<typename VL_ADDR_T, typename VL_DATA_T,
typename VL_ARUSER_T = bool, typename VL_RUSER_T = bool, typename VL_ID_T = sc_bv<4>>
struct axi_read_hdl_if: public sc_interface {

    static constexpr unsigned int lenWidth   = 8;
    static constexpr unsigned int sizeWidth  = 3;
    static constexpr unsigned int burstWidth = 2;
    static constexpr unsigned int respWidth = 2;

    sc_signal<VL_ID_T> arid;
    sc_signal<VL_ADDR_T> araddr;
    sc_signal<sc_bv<lenWidth>> arlen;
    sc_signal<sc_bv<sizeWidth>> arsize;
    sc_signal<sc_bv<burstWidth>> arburst;
    sc_signal<VL_ARUSER_T> aruser;
    sc_signal<bool> arvalid;
    sc_signal<bool> arready;

    sc_signal<VL_ID_T> rid;
    sc_signal<VL_DATA_T> rdata;
    sc_signal<bool> rlast;
    sc_signal<sc_bv<respWidth>> rresp;
    sc_signal<VL_RUSER_T> ruser;
    sc_signal<bool> rvalid;
    sc_signal<bool> rready;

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
// edge. Either way the BFM holds no beat of its own, except that an R
// channel carrying bursts to a cycle-mode BFM is read a burst at a time,
// when the burst's first beat goes on the pins.
template<typename ADDR_T, typename DATA_T, typename VL_ADDR_T, typename VL_DATA_T,
         typename VL_ARUSER_T = bool, typename VL_RUSER_T = bool, typename VL_ID_T = sc_bv<4>,
         typename ARU = std::monostate, typename RU = std::monostate, typename ID = _axiIdT, unsigned IDW = 4>
class axi_read_src_bfm: public sc_module {

public:

    axi_read_out<ADDR_T, DATA_T, ARU, RU, ID, IDW> if_p;
    sc_port<axi_read_hdl_if<VL_ADDR_T, VL_DATA_T, VL_ARUSER_T, VL_RUSER_T, VL_ID_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (axi_read_src_bfm);

    axi_read_src_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_arWithdrawn(name(), "HDL lowered ARVALID or changed the AR between an edge with ARREADY low and the next edge", "clock edges", false, true) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_ar_thread);
        SC_THREAD(bfm_driver_r_thread);
        bfmEdgeHub::on(clk, true, [this] { clock_rise(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        m_chnl = dynamic_cast<axi_read_channel<ADDR_T, DATA_T, ARU, RU, ID, IDW> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an axi_read_channel");
        if_p->setCycleTransaction(PORTTYPE_OUT);
        m_r = dynamic_cast<rdy_vld_channel<axiReadRespSt<DATA_T, RU, ID, IDW>> *>(m_chnl->m_data_in.get_interface());
        Q_ASSERT_CTX(m_r != nullptr, name(), "axi_read channel does not carry R on a rdy_vld_channel");
        m_r->setExternalEvent(&m_rOffer);
        m_r->setBfmWatched();
        m_ar = dynamic_cast<rdy_vld_channel<arT> *>(m_chnl->m_addr_in.get_interface());
        Q_ASSERT_CTX(m_ar != nullptr, name(), "axi_read channel does not carry AR on a rdy_vld_channel");
        m_arDriver.emplace(*m_ar, clk, rst_n, hdl_if_p->arvalid, hdl_if_p->arready, m_clock, m_arWithdrawn, [this](arT &ar_data) {
            ar_data.arid = (ID) hdl_if_p->arid.read().to_uint();
            bfmUnpackFromSig(hdl_if_p->araddr, ar_data.araddr);
            ar_data.arlen = (uint8_t) hdl_if_p->arlen.read().to_uint();
            ar_data.arsize = (_axiSizeT) hdl_if_p->arsize.read().to_uint();
            ar_data.arburst = (_axiBurstT) hdl_if_p->arburst.read().to_uint();
            if constexpr (hasOptionalPayload<ARU>) { bfmUnpackFromSig(hdl_if_p->aruser, ar_data.user); }
        });
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_arWithdrawn.report();
    }

    void bfm_driver_ar_thread() {
        bfmClockActive _clkAct(clk);
        wait(SC_ZERO_TIME);
        m_arDriver->waitLiveEdge();
        m_arDriver->run([this](arT &ar_data) { if_p->sendAddr(ar_data); }, [this] { m_arDriver->waitOutReset(); });
    }

    // During ARESETn the port_socket drains outstanding AR with dummy beats.
    // The BFM takes them at once and drives none, as the DUT ignores R in
    // reset, and takes a beat whose drive point comes in reset there, undriven.
    // A beat waiting on the pins when reset asserts is dropped too: it
    // leaves the pins in the delta after rst_n falls (bfmDrivenBeat), and
    // the next edge takes it.
    void bfm_driver_r_thread() {
        bfmClockActive _clkAct(clk);
        axiReadRespSt<DATA_T, RU, ID, IDW> r_data;
        const VL_ID_T zeroId(0);
        const VL_DATA_T zeroData(0);
        VL_DATA_T packData(0);
        const VL_RUSER_T zeroRuser(0);
        VL_RUSER_T packRuser(0);
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this, &zeroId, &zeroData, &zeroRuser] {
            (void)zeroRuser;
            hdl_if_p->rvalid = 0;
            hdl_if_p->rid = zeroId;
            hdl_if_p->rdata = zeroData;
            hdl_if_p->rresp = 0;
            hdl_if_p->rlast = 0;
            if constexpr (hasOptionalPayload<RU>) { hdl_if_p->ruser = zeroRuser; }
        });
        wait(SC_ZERO_TIME);
        while (true) {
            // The beat just taken leaves the pins one step after its edge.
            beat.lower();
            // A burst on a multicycle channel is read when its first beat
            // goes on the pins.
            const bool bursts = m_r->isMultiCycle();
            if (bursts) {
                bfmClockIdle _idle(m_clock.shared());
                if_p->receiveDataCycle(r_data);
            } else {
                while (!m_r->offered(r_data)) {
                    bfmClockIdle _idle(m_clock.shared());
                    wait(m_rOffer);
                }
            }
            if (rst_n.read()) {
                m_clock.waitDrivePoint(clk);
            }
            if (!rst_n.read()) {
                if (!bursts) {
                    if_p->receiveDataCycle(r_data);
                }
                continue;
            }
            m_clock.driving();
            hdl_if_p->rvalid = 1;
            hdl_if_p->rid = r_data.rid;
            bfmPackToSig(hdl_if_p->rdata, packData, r_data.rdata);
            hdl_if_p->rresp = r_data.rresp;
            hdl_if_p->rlast = r_data.rlast;
            if constexpr (hasOptionalPayload<RU>) { bfmPackToSig(hdl_if_p->ruser, packRuser, r_data.user); }
            auto taken = [this] { return !rst_n.read() || hdl_if_p->rready.read(); };
            if (bursts) {
                do {
                    beat.heldEdge();
                } while (!taken());
                continue;
            }
            sc_time sampled;
            const bool certain = m_clock.waitTakenIdle(beat, taken, [] {}, [](uint64_t) {},
                                                       hdl_if_p->rready.value_changed_event(), sampled);
            if_p->receiveDataCycle(r_data);
            if (certain && !m_clock.waitTakenEdge(beat, taken, sampled, m_lowered, hdl_if_p->rready.value_changed_event())) {
                do {
                    beat.heldEdge();
                } while (!taken());
            }
        }
    }

    void clock_rise() {
        m_clock.rose();
        m_arDriver->sampleEdge();
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    using arT = axiReadAddressSt<ADDR_T, ARU, ID, IDW>;

    axi_read_channel<ADDR_T, DATA_T, ARU, RU, ID, IDW> * m_chnl = nullptr;
    rdy_vld_channel<axiReadRespSt<DATA_T, RU, ID, IDW>> * m_r = nullptr;
    rdy_vld_channel<arT> * m_ar = nullptr;
    std::optional<rdyVldSrcDriver<arT>> m_arDriver;
    sc_event m_rOffer;
    bfmSameClockAnswer m_clock;
    bfmReadyLowered m_lowered;
    bfmContractCheck m_arWithdrawn;

};

template<typename ADDR_T, typename DATA_T, typename VL_ADDR_T, typename VL_DATA_T,
         typename VL_ARUSER_T = bool, typename VL_RUSER_T = bool, typename VL_ID_T = sc_bv<4>,
         typename ARU = std::monostate, typename RU = std::monostate, typename ID = _axiIdT, unsigned IDW = 4>
class axi_read_dst_bfm: public sc_module {

public:

    axi_read_in<ADDR_T, DATA_T, ARU, RU, ID, IDW> if_p;
    sc_port<axi_read_hdl_if<VL_ADDR_T, VL_DATA_T, VL_ARUSER_T, VL_RUSER_T, VL_ID_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (axi_read_dst_bfm);

    axi_read_dst_bfm(sc_module_name modulename) :
        m_lowered(name()),
        m_rWithdrawn(name(), "HDL lowered RVALID or changed the R beat between an edge with RREADY low and the next edge", "clock edges", false, true) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_ar_thread);
        SC_THREAD(bfm_driver_r_thread);
        bfmEdgeHub::on(clk, true, [this] { clock_rise(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { clock_fall(); });
    }

    virtual void end_of_elaboration() {
        m_chnl = dynamic_cast<axi_read_channel<ADDR_T, DATA_T, ARU, RU, ID, IDW> *>(bfmChannel(if_p.get_interface()));
        Q_ASSERT_CTX(m_chnl != nullptr, name(), "BFM is bound to an interface that is not an axi_read_channel");
        if_p->setCycleTransaction(PORTTYPE_IN);
        m_ar = dynamic_cast<rdy_vld_channel<axiReadAddressSt<ADDR_T, ARU, ID, IDW>> *>(m_chnl->m_addr_in.get_interface());
        Q_ASSERT_CTX(m_ar != nullptr, name(), "axi_read channel does not carry AR on a rdy_vld_channel");
        m_ar->setExternalEvent(&m_arOffer);
        m_ar->setBfmWatched();
        m_r = dynamic_cast<rdy_vld_channel<rT> *>(m_chnl->m_data_in.get_interface());
        Q_ASSERT_CTX(m_r != nullptr, name(), "axi_read channel does not carry R on a rdy_vld_channel");
        m_rDriver.emplace(*m_r, clk, rst_n, hdl_if_p->rvalid, hdl_if_p->rready, m_clock, m_rWithdrawn, [this](rT &r_data) {
            r_data.rid = (ID) hdl_if_p->rid.read().to_uint();
            bfmUnpackFromSig(hdl_if_p->rdata, r_data.rdata);
            r_data.rresp = (_axiResponseT) hdl_if_p->rresp.read().to_uint();
            r_data.rlast = (bool) hdl_if_p->rlast.read();
            if constexpr (hasOptionalPayload<RU>) { bfmUnpackFromSig(hdl_if_p->ruser, r_data.user); }
        });
    }

    virtual void end_of_simulation() {
        m_lowered.report();
        m_rWithdrawn.report();
    }

    // A reset takes the AR off the pins until the first edge out of it
    // (bfmDrivenBeat).
    void bfm_driver_ar_thread() {
        bfmClockActive _clkAct(clk);
        axiReadAddressSt<ADDR_T, ARU, ID, IDW> ar_data;
        const VL_ID_T zeroId(0);
        const VL_ADDR_T zeroAddr(0);
        VL_ADDR_T packAddr(0);
        const VL_ARUSER_T zeroAruser(0);
        VL_ARUSER_T packAruser(0);
        bfmDrivenBeat beat(m_clock, clk, rst_n, [this, &zeroId, &zeroAddr, &zeroAruser] {
            (void)zeroAruser;
            hdl_if_p->arvalid = 0;
            hdl_if_p->arid = zeroId;
            hdl_if_p->araddr = zeroAddr;
            hdl_if_p->arlen = 0;
            hdl_if_p->arsize = 0;
            hdl_if_p->arburst = 0;
            if constexpr (hasOptionalPayload<ARU>) { hdl_if_p->aruser = zeroAruser; }
        }, [this, &ar_data, &packAddr, &packAruser] {
            (void)packAruser;
            hdl_if_p->arvalid = 1;
            hdl_if_p->arid = ar_data.arid;
            bfmPackToSig(hdl_if_p->araddr, packAddr, ar_data.araddr);
            hdl_if_p->arlen = ar_data.arlen;
            hdl_if_p->arsize = ar_data.arsize;
            hdl_if_p->arburst = ar_data.arburst;
            if constexpr (hasOptionalPayload<ARU>) { bfmPackToSig(hdl_if_p->aruser, packAruser, ar_data.user); }
        });
        wait(SC_ZERO_TIME);
        do { wait(clk.posedge_event()); } while (!rst_n);
        m_clock.rose();
        while (true) {
            // The beat just taken leaves the pins one step after its edge.
            beat.lower();
            while (!m_ar->offered(ar_data)) {
                bfmClockIdle _idle(m_clock.shared());
                wait(m_arOffer);
            }
            beat.raise();
            auto arready = [this] { return hdl_if_p->arready.read(); };
            sc_time sampled;
            const bool certain = m_clock.waitTakenIdle(beat, arready, [] {}, [](uint64_t) {},
                                                       hdl_if_p->arready.value_changed_event(), sampled);
            if_p->receiveAddr(ar_data);
            if (certain && !m_clock.waitTakenEdge(beat, arready, sampled, m_lowered, hdl_if_p->arready.value_changed_event())) {
                do {
                    beat.heldEdge();
                } while (!arready());
            }
        }
    }

    void bfm_driver_r_thread() {
        bfmClockActive _clkAct(clk);
        wait(SC_ZERO_TIME);
        m_rDriver->waitLiveEdge();
        m_rDriver->run([this](rT &r_data) { if_p->sendDataCycle(r_data); }, nullptr);
    }

    void clock_rise() {
        m_clock.rose();
        m_rDriver->sampleEdge();
    }

    void clock_fall() {
        m_clock.fell();
    }

private:

    using rT = axiReadRespSt<DATA_T, RU, ID, IDW>;

    axi_read_channel<ADDR_T, DATA_T, ARU, RU, ID, IDW> * m_chnl = nullptr;
    rdy_vld_channel<axiReadAddressSt<ADDR_T, ARU, ID, IDW>> * m_ar = nullptr;
    rdy_vld_channel<rT> * m_r = nullptr;
    std::optional<rdyVldSrcDriver<rT>> m_rDriver;
    sc_event m_arOffer;
    bfmSameClockAnswer m_clock;
    bfmReadyLowered m_lowered;
    bfmContractCheck m_rWithdrawn;

};

#endif /* AXI_READ_BFM_H_ */
