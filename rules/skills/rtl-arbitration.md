---
name: rtl-arbitration
description: Guide for using the A2C Pro arbitration modules (memArb, vldAckArb, lockLocation, rrArb) in SystemVerilog
---
# Skill: RTL arbitration

## Purpose
Share one memory port or one destination between several requesters with the arbitration modules.

## Availability
These modules ship only with A2C Pro, in `builder/pro/common/systemVerilog`. `a2cPro.f` adds that directory to the Verilator path. A base-only project does not have them and writes its own arbiter.

## Instructions

Instantiate the modules after `// GENERATED_CODE_END`. Pack each request vector and array with a concatenation. The rightmost element is index 0.

In a block that runs in Tandem, the RTL publishes each grant so the model replays it. **systemc-synchlock** section 4 shows the lock name, the site values, the wrapper's `registerLock` call and the publishing block.

### Clock and reset
`.*` binds `clk` and `rst_n`, which is the block's default domain (`rtl-core.md`). An arbiter on another clock binds that clock and its own reset explicitly: `.clk(clkSlow), .rst_n(rstSlow_n)`.

### 1. `rrArb`
Round-robin arbiter, used inside the others.
*   Parameters: `NUM_ARB`.
*   `gnt` is a one-hot grant of `req`, combinational. `gntIdx` is its index and `gntVld` is `|req`.
*   Order. `gnt` goes to the first requester at or after a pointer, in rising index order, wrapping from `NUM_ARB-1` to 0. After reset the pointer is at index 0.
*   Pulse `next` when the granted requester is served. If `gnt` has held for a cycle, the pointer has moved to that requester, and `next` moves it one past, so the order is plain round robin. If `next` comes in the grant's first cycle and the pointer was not already on that requester, the pointer moves one position from where it was. That leaves it at or before the requester just served, which can then win again while a requester further on waits.
*   Longest wait. A requester that holds `req` is granted after at most `NUM_ARB-1` grants to others. In the first-cycle case all of them can go to one requester. In cycles, the wait is that many grants times the longest any holder takes to pulse `next`.

### 2. `memArb`
Several readers and writers share one `a2c_memory_if` port.
*   Parameters: `dataSt`, `addrSt`, `NUM_ARB_RD`, `NUM_ARB_WR`, `WRITE_PRIORITY` (default 1).
*   Each requester holds `rdReq[i]` and `rdAddr[i]`, or `wrReq[i]`, `wrAddr[i]` and `wrData[i]`, until its ack.
*   `rdAck` and `wrAck` are combinational, one-hot, and high in the cycle the memory is accessed.
*   `rdData` is one shared bus, not one per reader. It is valid the cycle after `rdAck`, for the reader that was acked.
*   Order. One access per cycle. With `WRITE_PRIORITY = 1` any write request beats every read, so a read goes only in a cycle with no write request. With `0` writes go only when no read is requested. Writers among themselves, and readers among themselves, go through an `rrArb` each, which gets `next` in the cycle of each access. That is `rrArb`'s first-cycle case, so one requester can win up to `NUM_ARB_WR-1` times in a row as a writer, or `NUM_ARB_RD-1` as a reader.
*   Longest wait. With `WRITE_PRIORITY = 1` a writer waits at most `NUM_ARB_WR-1` cycles. A reader waits at most `NUM_ARB_RD-1` read cycles plus every cycle a write takes, so continuous writes starve reads. The specification must limit the write rate, or reads have no bound. With `0` the same holds the other way round: the specification must limit the read rate, or writes have no bound. With `0`, a locking read that waits for another reader's lock keeps `rdReq` high, so no write goes while it waits. If the lock holder must write before it drops `rdLock`, as in a read-modify-write, the two wait on each other forever. Use `1` when any reader locks.
*   `rdLock[i]` makes a read also take a lock on its address through `lockLocation`. The read is acked only when the lock is granted. A locking read whose lock another reader holds uses its cycle with no ack and tries again at its next turn, so its wait also includes how long the holder keeps the lock. The lock holds while `rdLock[i]` stays high and releases when it drops. Tie `rdLock` to `'0` when no reader locks.
*   A lock blocks only other locking reads (`rdLock` high) of the same address. Writes and non-locking reads ignore it. To make a read-modify-write atomic, every writer of the address must first take the lock through a locking read.

```systemverilog
memArb #(
    .dataSt     (tagEntrySt),
    .addrSt     (tagAddrT),
    .NUM_ARB_RD (2),
    .NUM_ARB_WR (1)
) uTagTableArb (
    .rdReq    ({rdReqB, rdReqA}),
    .rdLock   ('0),
    .rdAddr   ({rdAddrB, rdAddrA}),
    .rdData   (tagRdData),
    .rdAck    ({rdAckB, rdAckA}),
    .wrReq    (wrReq),
    .wrAddr   (wrAddr),
    .wrData   (wrData),
    .wrAck    (wrAck),
    .memoryIf (tagTable),
    .*
);
```

`tagTable` is the block-side `a2c_memory_if` of a memory the block declares in YAML (`rtl-interfaces.md`).

### 3. `vldAckArb`
Several sources share one valid/ack destination, such as a `a2c_push_ack_if`.
*   Parameters: `dataSt`, `NUM_ARB`.
*   Each source holds `arbVld[i]` and `arbData[i]` until `arbAck[i]`.
*   `vld` is high while any source is valid, and `data` is the granted source's data. `arbAck[i]` is high in the cycle the destination's `ack` meets `vld` for source `i`.
*   Order. Round robin through `rrArb` on `arbVld`, starting at index 0 after reset, with `next` on each `arbAck`. If the destination acks in a source's first granted cycle, that is `rrArb`'s first-cycle case. If it holds `ack` low for a cycle or more, the order is plain round robin.
*   Longest wait. A source that holds `arbVld` is acked after at most `NUM_ARB-1` acks to other sources. In cycles, that is those acks times the longest the destination takes to ack, so the specification must bound the destination's ack time too.

```systemverilog
vldAckArb #(
    .dataSt  (unlockSt),
    .NUM_ARB (2)
) uUnlockArb (
    .arbVld  ({unlockVldB, unlockVldA}),
    .arbAck  ({unlockAckB, unlockAckA}),
    .arbData ({unlockDataB, unlockDataA}),
    .vld     (unlock.push),
    .ack     (unlock.ack),
    .data    (unlock.data),
    .*
);
```

### 4. `lockLocation`
Grants a lock on a location, such as an address, to at most one holder at a time.
*   Parameters: `NUM_REQ`, `lockT`.
*   Raise `req[i]` with `location[i]`. `gnt[i]` rises in the same cycle if no current holder has that location.
*   Keep `lockReq[i]` high to hold the lock. `gnt[i]` stays high while it does. Drop `lockReq[i]` to release.
*   The check compares against locks held from earlier cycles, so two new requests for the same location in one cycle can both be granted. Present at most one new request per cycle, for example by driving `req` from a one-hot `rrArb` grant as `memArb` does.

```systemverilog
lockLocation #(
    .NUM_REQ (2),
    .lockT   (lockAddrT)
) uAddrLock (
    .req      ({reqB, reqA}),
    .lockReq  ({holdB, holdA}),
    .location ({locB, locA}),
    .gnt      ({gntB, gntA}),
    .*
);
```

### Combinational grants and boundary readies
`rrArb` `gnt`, `vldAckArb` `arbAck`, and `memArb` `rdAck` and `wrAck` are combinational. Each follows the requests in the same clock. Inside a block that is fine. Driving a boundary ready or ack straight from one of them breaks the boundary rule in `rtl-interfaces.md`, section 5. A request on one port could then lower the ready of another port after its beat was taken.

On `a2c_rdy_vld_if` and `a2c_axi4_stream_if` ports, register the grant instead. Hold it in a flop, so a port's ready changes only at a clock edge, and keep it with one port at all times:
*   Drive each port's ready from the grant flop.
*   At each edge, hand the grant to the next waiting port. If no other port is waiting, leave it where it is.

On `a2c_rdy_vld_if` and `a2c_axi4_stream_if` ports, the holder's ready is already high, so a holder that streams alone loses no clock. Ports that all wait take turns at one beat per clock. With two ports, a port that does not hold the grant waits one clock for it. Two ports need only one flop:

```systemverilog
// inA and inB are a2c_rdy_vld_if.dst ports of cmdSt. beatVld and beatData go to
// logic that accepts every cycle.
logic beatVld;
cmdSt beatData;

// gntB low: port A holds the grant. gntB high: port B holds it.
`DFF_INST(logic, gntB)

always_comb begin
    inA.rdy  = !gntB;
    inB.rdy  = gntB;
    beatVld  = gntB ? inB.vld  : inA.vld;
    beatData = gntB ? inB.data : inA.data;
    // At the edge, hand the grant to the other port if it is waiting.
    n_gntB   = gntB ? !inA.vld : inB.vld;
end
```

For more ports, hold the grant as a one-hot flop. Compute the next holder with `rrArb`, with `req` set to the valids of every port but the holder. Load it at the edge when that `rrArb` has a grant. Tie `next` low. `rrArb`'s pointer then follows its grant, which is the new holder, so the order is plain round robin. A waiting port gets the grant within N-1 clocks. Pulsing `next` on the load would step the old pointer instead, the first-cycle case in section 1, and one port could win twice while another waits.

On `_ack` ports, the registered `ack` flops of `rtl-interfaces.md`, section 4, are the grant. At most one port's `ack` is high at a time. The arbiter picks which `ack` rises next, and the block takes the data of the port whose `ack` is high. A port holds the grant from the edge its `ack` rises to the edge that takes its request. The ports share one transfer every 2 clocks. With both ports waiting they alternate, and a request is taken within 4 clocks. A `pop_ack` or `req_ack` port must also have its `rdata` ready in the `ack` cycle. If it cannot, raise its `ack` one clock later. Two ports:

```systemverilog
// inA and inB are a2c_push_ack_if.dst ports of cmdSt. beatVld and beatData go to
// logic that accepts every cycle.
logic beatVld;
cmdSt beatData;
logic pickA;

`DFF_INST(logic, ackA)
`DFF_INST(logic, ackB)
// lastB high: the last ack went to port B.
`DFF_INST(logic, lastB)

always_comb begin
    // With both waiting, the port not served last goes next.
    pickA    = inA.push && (!inB.push || lastB);
    n_ackA   = inA.push && !ackA && !ackB && pickA;
    n_ackB   = inB.push && !ackA && !ackB && !pickA;
    n_lastB  = n_ackB || (lastB && !n_ackA);
    beatVld  = ackA || ackB;
    beatData = ackB ? inB.data : inA.data;
end
assign inA.ack = ackA;
assign inB.ack = ackB;
```
