//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=consumer --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi4_stream_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
// GENERATED_CODE_END
#include "testController.h"
// user #includes here
// GENERATED_CODE_BEGIN --template=moduleExport
export module axiDemo_consumer.block;
import axiDemo_consumer.base;
import axiDemo;
// GENERATED_CODE_END
// user imports here
// GENERATED_CODE_BEGIN --template=classDecl
using namespace axiDemo_ns;
export SC_MODULE(consumer), public blockBase, public consumerBase
{
private:

public:

    consumer(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~consumer() override = default;

    // GENERATED_CODE_END
    // block implementation members
    void end_of_elaboration() override;

    void inAXI0Rd(void);
    void inAXI1Rd(void);
    void inAXIArb(void);
    void inAXI0Wr(void);
    void inAXI1Wr(void);
    void inAXI2Wr(void);
    void inAXI3Wr(void);
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(consumer);

// === Block factory registration (consumer) ===
void register_consumer_variants() {
    instanceFactory::registerBlock("consumer_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<consumer>(blockName, variant, bbMode)); }, "", "axiDemo");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _consumer_registered = (register_consumer_variants(), 0);
} // namespace
// === End block factory registration ===

consumer::consumer(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("consumer", name(), bbMode)
        ,consumerBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(inAXI0Rd);
    SC_THREAD(inAXI1Rd);
    SC_THREAD(inAXIArb);
    SC_THREAD(inAXI0Wr);
    SC_THREAD(inAXI1Wr);
    SC_THREAD(inAXI2Wr);
    SC_THREAD(inAXI3Wr);
};

#define LOOPCOUNT 10000
// send and recieve multicycle transactions
void consumer::inAXI0Rd(void)
{
    std::string test_name = "test_axird0";
    testController &controller = testController::GetInstance();
    controller.register_test_name(test_name);
    controller.wait_test(test_name);
    for(int loop=0; loop < LOOPCOUNT; loop++) {
        axiReadAddressSt<axiAddrSt> addr;
        axiReadRespSt<axiDataSt> *resp; // array of max number of bursts
        resp = reinterpret_cast<axiReadRespSt<axiDataSt> *>(axiRd0->getWritePtr());
        axiRd0->receiveAddr(addr);
        int num_bursts = addr.arlen + 1;
        for (int i = 0; i < num_bursts; i++)
        {
            resp[i].rresp = AXIRESP_OKAY;
            resp[i].rid = addr.arid;
            resp[i].rdata.data = i * 0x01010101;
        }
        axiRd0->sendData(*resp, num_bursts);
    }
    controller.test_complete(test_name);
}
// The per-beat ports declare it before the run starts, as the channel asserts.
void consumer::end_of_elaboration()
{
    axiRd1->setCycleTransaction(PORTTYPE_IN);
    axiWr1->setCycleTransaction(PORTTYPE_IN);
    axiWr3->setCycleTransaction(PORTTYPE_IN);
}

// send and recieve single cycle transactions
void consumer::inAXI1Rd(void)
{
    std::string test_name = "test_axird1";
    testController &controller = testController::GetInstance();
    controller.register_test_name(test_name);
    controller.wait_test(test_name);
    for(int loop=0; loop < LOOPCOUNT; loop++) {
        axiReadAddressSt<axiAddrSt> addr;
        axiReadRespSt<axiDataSt> resp;
        axiRd1->receiveAddr(addr);
        for (int i = 0; i < 256; i++)
        {
            resp.rresp = AXIRESP_OKAY;
            resp.rid = addr.arid;
            resp.rdata.data = i * 0x01010101;
            resp.rlast = (i == 255);
            axiRd1->sendDataCycle(resp);
        }
    }
    controller.test_complete(test_name);
}

// Single consumer thread arbitrating between two axi_read dst ports with the
// documented pattern: bind both ports' address sub-channel to one shared
// sc_event, scan isActive() under a wait loop, and service whichever port(s)
// woke the thread. Each response is sent back on the same port its address
// arrived on, so a misroute (wrong port serviced, or wrong response value)
// shows up as a data mismatch on the producer side.
// ARB_AXI_TEST_COUNT must match the value used in producer.cppm.
#define ARB_AXI_TEST_COUNT 20
void consumer::inAXIArb(void)
{
    std::string test_name = "test_axird_arb";
    testController &controller = testController::GetInstance();
    controller.register_test_name(test_name);
    controller.wait_test(test_name);

    sc_event arbEvent;
    axiRd2->setExternalEvent(&arbEvent);
    axiRd3->setExternalEvent(&arbEvent);

    int serviced2 = 0;
    int serviced3 = 0;
    while (serviced2 < ARB_AXI_TEST_COUNT || serviced3 < ARB_AXI_TEST_COUNT) {
        while (axiRd2->isNotActive() && axiRd3->isNotActive()) {
            wait(arbEvent);
        }
        if (axiRd2->isActive()) {
            axiReadAddressSt<axiAddrSt> addr;
            axiRd2->receiveAddr(addr);
            axiReadRespSt<axiDataSt> *resp = reinterpret_cast<axiReadRespSt<axiDataSt> *>(axiRd2->getWritePtr());
            resp[0].rresp = AXIRESP_OKAY;
            resp[0].rid = addr.arid;
            resp[0].rlast = true;
            resp[0].rdata.data = 0x2000 + serviced2;
            axiRd2->sendData(*resp, 1);
            serviced2++;
        }
        if (axiRd3->isActive()) {
            axiReadAddressSt<axiAddrSt> addr;
            axiRd3->receiveAddr(addr);
            axiReadRespSt<axiDataSt> *resp = reinterpret_cast<axiReadRespSt<axiDataSt> *>(axiRd3->getWritePtr());
            resp[0].rresp = AXIRESP_OKAY;
            resp[0].rid = addr.arid;
            resp[0].rlast = true;
            resp[0].rdata.data = 0x3000 + serviced3;
            axiRd3->sendData(*resp, 1);
            serviced3++;
        }
    }
    log_.logPrint(std::format("test_axird_arb: serviced {} on axiRd2, {} on axiRd3", serviced2, serviced3), LOG_ALWAYS);
    controller.test_complete(test_name);
}

// send and recieve multicycle transactions
void consumer::inAXI0Wr(void)
{
    std::string test_name = "test_axiwr0";
    testController &controller = testController::GetInstance();
    controller.register_test_name(test_name);
    controller.wait_test(test_name);
    for(int loop=0; loop < LOOPCOUNT; loop++) {
        axiWriteAddressSt<axiAddrSt> addr;
        axiWriteDataSt<axiDataSt, axiStrobeSt> *data; // array of max number of bursts
        axiWriteDataSt<axiDataSt, axiStrobeSt> dummy;
        axiWriteRespSt<> resp;
        axiWr0->receiveAddr(addr);
        int num_bursts = addr.awlen + 1;
        axiWr0->receiveData(dummy);
        data = reinterpret_cast<axiWriteDataSt<axiDataSt, axiStrobeSt> *>(axiWr0->getReceiveDataPtr());
        resp.bresp = AXIRESP_OKAY;
        for (int i = 0; i < num_bursts; i++)
        {
            if (data[i].wid != addr.awid ||
                data[i].wdata.data != (axiDataT)i * 0x01010101 ||
                data[i].wstrb.strobe != 0xF ||
                ((i == 255) != data[i].wlast))
            {
                log_.logPrint("Data mismatch");
                resp.bresp = AXIRESP_SLVERR;
            }
        }
        resp.bid = addr.awid;
        axiWr0->sendResp(resp);
    }
    controller.test_complete(test_name);
}
// send multicycle transaction and recieve single cycle transaction
void consumer::inAXI1Wr(void)
{
    std::string test_name = "test_axiwr1";
    testController &controller = testController::GetInstance();
    controller.register_test_name(test_name);
    controller.wait_test(test_name);
    for(int loop=0; loop < LOOPCOUNT; loop++) {
        axiWriteAddressSt<axiAddrSt> addr;
        axiWriteDataSt<axiDataSt, axiStrobeSt> data;
        axiWriteRespSt<> resp;
        axiWr1->receiveAddr(addr);
        int num_bursts = addr.awlen + 1;
        for (int i = 0; i < num_bursts; i++)
        {
            axiWr1->receiveDataCycle(data);
            if (data.wid != addr.awid ||
                data.wdata.data != (axiDataT)i * 0x01010101 ||
                data.wstrb.strobe != 0xF ||
                ((i == 255) != data.wlast))
            {
                log_.logPrint("Data mismatch");
                resp.bresp = AXIRESP_SLVERR;
            } else {
                resp.bresp = AXIRESP_OKAY;
            }
        }
        resp.bid = addr.awid;
        axiWr1->sendRespCycle(resp);
    }
    controller.test_complete(test_name);

}
// send single cycle transaction and recieve multicycle transaction
void consumer::inAXI2Wr(void)
{
    std::string test_name = "test_axiwr2";
    testController &controller = testController::GetInstance();
    controller.register_test_name(test_name);
    controller.wait_test(test_name);
    for(int loop=0; loop < LOOPCOUNT; loop++) {
        axiWriteAddressSt<axiAddrSt> addr;
        axiWriteDataSt<axiDataSt, axiStrobeSt> *data; // array of max number of bursts
        axiWriteDataSt<axiDataSt, axiStrobeSt> dummy;
        axiWriteRespSt<> resp;
        resp.bresp = AXIRESP_OKAY;
        axiWr2->receiveAddr(addr);
        int num_bursts = addr.awlen + 1;
        axiWr2->receiveData(dummy);
        data = reinterpret_cast<axiWriteDataSt<axiDataSt, axiStrobeSt> *>(axiWr2->getReceiveDataPtr());
        for (int i = 0; i < num_bursts; i++)
        {
            if (data[i].wid != addr.awid ||
                data[i].wdata.data != (axiDataT)i * 0x01010101 ||
                data[i].wstrb.strobe != 0xF ||
                ((i == 255) != data[i].wlast))
            {
                log_.logPrint("Data mismatch");
                resp.bresp = AXIRESP_SLVERR;
            }
        }
        resp.bid = addr.awid;
        axiWr2->sendResp(resp);
    }
    controller.test_complete(test_name);
}

// send and recieve single cycle transactions
void consumer::inAXI3Wr(void)
{
    std::string test_name = "test_axiwr3";
    testController &controller = testController::GetInstance();
    controller.register_test_name(test_name);
    controller.wait_test(test_name);
    for(int loop=0; loop < LOOPCOUNT; loop++) {
        axiWriteAddressSt<axiAddrSt> addr;
        axiWriteDataSt<axiDataSt, axiStrobeSt> data;
        axiWriteRespSt<> resp;
        resp.bresp = AXIRESP_OKAY;
        axiWr3->receiveAddr(addr);
        int num_bursts = addr.awlen + 1;
        for (int i = 0; i < num_bursts; i++)
        {
            axiWr3->receiveDataCycle(data);
            if (data.wid != addr.awid ||
                data.wdata.data != (axiDataT)i * 0x01010101 ||
                data.wstrb.strobe != 0xF ||
                ((i == 255) != data.wlast))
            {
                log_.logPrint("Data mismatch");
                resp.bresp = AXIRESP_SLVERR;
            }
        }
        resp.bid = data.wid;
        axiWr3->sendRespCycle(resp);
    }
    controller.test_complete(test_name);

}

