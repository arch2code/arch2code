`include "a2c_if_names.svh"
/*
 * Notify-Ack Interface (Blocking)
 *                   ______________________
 *  src.notify _____/                      \__
 *                                       __
 *  dst.ack    _________________________/  \__
 *
 */

interface `A2C_IF(notify_ack) #();

    logic notify;
    logic ack;

    // Source
    modport src (output notify, input ack);

    // Destination
    modport dst (input notify, output ack);

endinterface : `A2C_IF(notify_ack)
