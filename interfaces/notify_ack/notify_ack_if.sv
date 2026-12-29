/*
 * Notify-Ack Interface (Blocking)
 *                   ______________________
 *  src.notify _____/                      \__
 *                                       __
 *  dst.ack    _________________________/  \__
 *
 */

interface notify_ack_if #();

    /* verilator lint_off UNUSEDSIGNAL */
    logic notify;
    logic ack;
    /* verilator lint_on UNUSEDSIGNAL */

    // Source
    modport src (output notify, input ack);

    // Destination
    modport dst (input notify, output ack);

endinterface : notify_ack_if
