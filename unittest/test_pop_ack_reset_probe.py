#!/usr/bin/env python3
"""The pop_ack BFMs recover from a reset in the middle of a transfer (G9).

This is test_push_ack_reset_probe.py with POP defined: the stand-ins drive
pop, ack and rdata, the k-th pop stands for request k, and the completer
answers it with k plus 1000. It runs dstStalled, dstCall, srcAway, srcEarly,
srcMidReset, srcPoll and srcNone, and checks that each requester gets the
answer to its own pop, never the answer to one a reset abandoned. A pop carries no data, so srcOther would
repeat srcAway; srcAway already gives the pop after the reset a fresh answer.
"""

from test_push_ack_reset_probe import PROBE_SRC, main

if __name__ == '__main__':
    main('pop', '#define POP 1\n' + PROBE_SRC, ['dstStalled', 'dstCall', 'srcAway', 'srcEarly', 'srcMidReset', 'srcPoll', 'srcNone'])
