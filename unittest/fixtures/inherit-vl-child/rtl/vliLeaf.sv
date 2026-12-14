//

// GENERATED_CODE_PARAM --block=vliLeaf
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: vliLeaf
module vliLeaf
// Generated Import package statement(s)
import vliCont_package::*;
#(
    parameter int unsigned VLI_ALGO = 32'h0000_0001,
    parameter int unsigned VLI_WIDTH = 32'h0000_0008
)
(
    a2c_push_ack_if.src out,
    a2c_push_ack_if.dst in,
    input clk, rst_n
);

    // Module-local parameterizable type/struct declarations
    typedef logic[VLI_WIDTH-1:0] vliPixelT; //Parameterizable pixel word
    typedef struct packed {
        vliTagT tag; //Sample sequence tag
        vliAlgoT algo; //VLI_ALGO the leaf instance resolved
        vliWidT wid; //VLI_WIDTH the leaf instance resolved
        vliPixelT data; //Parameterizable pixel payload
        vliMarkT mark; //Trailing marker
    } vliSt;

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    // Combinational forwarder. The payload passes straight through with `algo`
    // and `wid` replaced by the parameters this instance elaborated at, which is
    // what the checker reads back. The handshake is a wire, so the leaf adds no
    // latency and both BFMs see the protocol they drove.
    vliSt inSt;
    vliSt fwd;

    always_comb begin
        inSt     = vliSt'(in.data);
        fwd      = inSt;
        fwd.algo = vliAlgoT'(VLI_ALGO);
        fwd.wid  = vliWidT'(VLI_WIDTH);
        // Arithmetic on the whole payload, wrapping at VLI_WIDTH. The driver
        // sets the top payload bit, so a module elaborated at a narrower width
        // has already lost it and wraps sooner; the checker's absolute
        // expectation then misses. A pass-through would carry the loss unseen.
        fwd.data = vliPixelT'(inSt.data + (1 << (VLI_WIDTH - 3)));
    end

    // Echoes the run's +vliGreet and +vliBias=<n> plusargs.
    initial begin
        int bias;
        if ($test$plusargs("vliGreet"))
            $display("vliLeaf plusarg vliGreet set");
        if ($value$plusargs("vliBias=%d", bias))
            $display("vliLeaf plusarg vliBias=%0d", bias);
    end

    assign out.push = in.push;
    assign out.data = fwd;
    assign in.ack   = out.ack;

endmodule: vliLeaf
