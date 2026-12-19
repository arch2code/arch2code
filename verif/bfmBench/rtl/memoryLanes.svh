// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// The memory bench's access sequence, memAccess() in model/memoryLanes.h.
// Included inside each memory lane module after bfmBenchShared.svh, with
// DEPTH, the words behind a lane, a power of two.

function automatic benchBit64T memRand(input benchBit64T seed, input int unsigned stream, input benchBit64T k);
    return benchMix(seed ^ 64'h0000_0000_6d65_6d00 ^ (64'(stream) << 56) ^ k);
endfunction

function automatic int unsigned memSlot(input benchBit64T seed, input int unsigned stream, input benchBit64T k);
    benchBit64T r;
    if (k < 64'(DEPTH)) begin
        return int'(k);
    end
    r = memRand(seed, stream, k) >> 4;
    return int'(r % 64'(DEPTH));
endfunction

// True when access k reads the word access k-1 named.
function automatic bit memReadBack(input benchBit64T seed, input int unsigned stream, input benchBit64T k);
    benchBit64T r;
    r = memRand(seed, stream, k);
    return k >= 64'(DEPTH) && k[0] && r[0];
endfunction

function automatic bit memWrite(input benchBit64T seed, input int unsigned stream, input benchBit64T k);
    benchBit64T r;
    if (k < 64'(DEPTH)) begin
        return 1'b1;
    end
    r = memRand(seed, stream, k);
    return !memReadBack(seed, stream, k) && r[1];
endfunction

function automatic int unsigned memAddr(input benchBit64T seed, input int unsigned stream, input benchBit64T k);
    return memReadBack(seed, stream, k) ? memSlot(seed, stream, k - 64'd1) : memSlot(seed, stream, k);
endfunction
