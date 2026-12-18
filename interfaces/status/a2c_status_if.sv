`include "a2c_if_names.svh"
interface `A2C_IF(status) #(
        parameter type data_t = logic
    );

    data_t data;

    // Source
    modport src (output data);

    // Destination
    modport dst (input data);

endinterface : `A2C_IF(status)
