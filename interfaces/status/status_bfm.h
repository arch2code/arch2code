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
        bfmClocks::add(if_p, clk, nullptr, true);
        SC_THREAD(bfm_driver_thread);
    }

    // Each edge publishes the value the pins held before it. A repeat changes
    // nothing on the channel, so after each edge the thread waits for the pins
    // to change instead (A2C_BFM_POLL=1 polls). A change in an edge's own
    // delta is read at that edge.
    void bfm_driver_thread() {
        bfmClockActive _clkAct(clk);
        static const bool poll = a2cEnvOn("A2C_BFM_POLL");
        bool edgeNow = false;
        while (true) {
            DATA_T data;
            if (!edgeNow) {
                wait(clk.posedge_event());
            }
            edgeNow = false;
            const VL_DATA_T pins = hdl_if_p->data.read();
            data.sc_unpack(pins);
            if_p->write(data);
            if (!poll) {
                {
                    bfmClockIdle _idle(clk);
                    wait(hdl_if_p->data.value_changed_event());
                }
                edgeNow = clk.posedge();
            }
        }
    }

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
