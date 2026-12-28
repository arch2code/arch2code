interface status_if #(
        parameter type data_t = logic
    );

    /* verilator lint_off UNUSEDSIGNAL */
    data_t data;
    /* verilator lint_on UNUSEDSIGNAL */

    // Source
    modport src (output data);

    // Destination
    modport dst (input data);

endinterface : status_if
