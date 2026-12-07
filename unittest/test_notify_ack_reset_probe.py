#!/usr/bin/env python3
"""The notify_ack BFMs recover from a reset in the middle of a transfer (G9).

This is test_push_ack_reset_probe.py with NOTIFY defined: the stand-ins drive
notify and ack, and the k-th event stands for request k. It runs dstStalled,
dstCall, srcAway, srcEarly, srcMidReset, srcPoll and srcNone. An event
carries no data, so srcOther would repeat srcAway.
"""

from test_push_ack_reset_probe import PROBE_SRC, main

if __name__ == '__main__':
    main('notify', '#define NOTIFY 1\n' + PROBE_SRC, ['dstStalled', 'dstCall', 'srcAway', 'srcEarly', 'srcMidReset', 'srcPoll', 'srcNone'])
