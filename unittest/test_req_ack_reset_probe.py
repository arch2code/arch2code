#!/usr/bin/env python3
"""The req_ack BFMs recover from a reset in the middle of a transfer (G9).

This is test_push_ack_reset_probe.py with REQ defined: the stand-ins drive
req, data, ack and rdata, and the completer answers each request with its
data plus 1000. It runs dstStalled, dstCall, srcAway, srcEarly, srcMidReset, srcPoll,
srcNone and srcOther, and checks that each requester gets the answer to its
own request, never the answer to one a reset abandoned.
"""

from test_push_ack_reset_probe import PROBE_SRC, main

if __name__ == '__main__':
    main('req', '#define REQ 1\n' + PROBE_SRC, ['dstStalled', 'dstCall', 'srcAway', 'srcEarly', 'srcMidReset', 'srcPoll', 'srcNone', 'srcOther'])
