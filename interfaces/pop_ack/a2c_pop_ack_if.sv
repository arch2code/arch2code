`include "a2c_if_names.svh"
/*
 * Pop-Ack Interface (Blocking)
 *                  ______________________
 *  src.pop   _____/                      \__
 *                                      __
 *  dst.ack   _________________________/  \__
 *                                      __
 *  dst.rdata _________________________/RD\__
 *
 */

interface `A2C_IF(pop_ack) #(
        parameter type rdata_t = logic
    );

    logic   pop;
    logic   ack;
    rdata_t rdata;

    // Source
    modport src (output pop, input ack, rdata);

    // Destination
    modport dst (input pop, output ack, rdata);

endinterface : `A2C_IF(pop_ack)
