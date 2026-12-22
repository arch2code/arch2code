#ifndef STATUS_BFM_H_
#define STATUS_BFM_H_

// copyright the arch2code project contributors, see https://bitbucket.org/arch2code/arch2code/src/main/LICENSE

#include "systemc.h"
#include "bfmContractCheck.h"
#include "a2cEnv.h"
#include "status_channel.h"

template<typename VL_DATA_T>
struct status_hdl_if: public sc_interface {
    sc_signal<VL_DATA_T> data;
};

template<typename DATA_T, typename VL_DATA_T>
class status_src_bfm: public sc_module {

public:

    status_out<DATA_T> if_p;
    sc_port<status_hdl_if<VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (status_src_bfm);

    status_src_bfm(sc_module_name modulename) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::onClockOnly(clk, true, [this] { m_clock.rose(); });
        bfmEdgeHub::onClockOnly(clk, false, [this] { m_clock.fell(); });
    }

    // The value the pins take at a rising edge reaches the model within that
    // clock, at the sample point: one time-resolution step before the offer
    // point once the clock's high phase is measured, one step after the edge
    // until then. A src BFM first offers a beat no earlier than the offer
    // point, so a model that peeks at or reads a beat the HDL first offers at
    // an edge sees the status the HDL set at that edge. A status that depends
    // combinationally on pins the BFMs drive one step after the edge is seen
    // in the same clock only when the high phase is at least six steps; one
    // that depends on a UVM driver's drive 100 ps after the edge only when half
    // the high phase less one step exceeds 100 ps. Otherwise it reaches the
    // model at the next clock's sample point, as does a change after the
    // sample point or while the clock is low. A repeat changes nothing on the
    // channel, so after each sample the thread waits for the pins to change
    // (A2C_BFM_POLL=1 samples every clock).
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        static const bool poll = a2cEnvOn("A2C_BFM_POLL");
        wait(clk.posedge_event());
        m_clock.rose();
        while (true) {
            waitSamplePoint();
            DATA_T data;
            data.sc_unpack(hdl_if_p->data.read());
            if_p->write(data);
            if (poll) {
                wait(clk.posedge_event());
                m_clock.rose();
            } else {
                bfmClockIdle _idle(clk);
                wait(hdl_if_p->data.value_changed_event());
            }
        }
    }

private:
    // Returns at this clock's sample point if it is still ahead, otherwise at
    // the next clock's. A high phase shorter than the one measured can end
    // before the sample point; the wait then goes on to the next clock's.
    void waitSamplePoint() {
        const sc_time step = sc_get_time_resolution();
        while (true) {
            if (m_clock.isHigh(clk)) {
                const sc_time now = sc_time_stamp();
                const sc_time at = m_clock.measured() ? m_clock.offerPoint() - step : m_clock.rise() + step;
                if (now <= at) {
                    if (now < at) {
                        wait(at - now);
                    }
                    if (m_clock.isHigh(clk)) {
                        return;
                    }
                }
            }
            wait(clk.posedge_event());
            m_clock.rose();
        }
    }

    bfmSameClockAnswer m_clock;

};

template<typename DATA_T, typename VL_DATA_T>
class status_dst_bfm: public sc_module {

public:

    status_in<DATA_T> if_p;
    sc_port<status_hdl_if<VL_DATA_T>> hdl_if_p;

    sc_in<bool> clk;
    sc_in<bool> rst_n;

    SC_HAS_PROCESS (status_dst_bfm);

    status_dst_bfm(sc_module_name modulename) {
        bfmClocks::add(if_p, clk, &m_clock, true);
        SC_THREAD(bfm_driver_thread);
        bfmEdgeHub::onClockOnly(clk, true, [this] { m_clock.rose(); });
    }

    // The channel's initial value, such as a register's defaultValue, taken
    // before any process runs.
    virtual void end_of_elaboration() {
        if_p->readNonBlocking(m_initial);
    }

    // No wait after the drive: the thread must be waiting on the channel when
    // the model writes, or a second change in one clock never reaches the pin.
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        // The initial value is on the pin at time 0. A model write at time 0
        // that ran before this thread goes on the pin at the drive point, as
        // every other write does.
        hdl_if_p->data = m_initial.sc_pack();
        DATA_T data;
        if_p->readNonBlocking(data);
        bool written = !(data.sc_pack() == m_initial.sc_pack());
        while (true) {
            if (!written) {
                bfmClockIdle _idle(clk);
                if_p->read(data);
            }
            written = false;
            // A change goes on the pin at the drive point of a handshake
            // BFM's answer: at once while the clock is high, one step after
            // the next rising edge while it is low. Take the value after the
            // wait, in case it changed again.
            m_clock.waitDrivePoint(clk);
            if_p->readNonBlocking(data);
            hdl_if_p->data = data.sc_pack();
        }
    }

private:

    bfmSameClockAnswer m_clock;
    DATA_T m_initial;

};

#endif /* STATUS_BFM_H_ */
