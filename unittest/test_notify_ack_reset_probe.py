#!/usr/bin/env python3
"""The notify_ack BFMs recover from a reset in the middle of a transfer (G9).

This is test_push_ack_reset_probe.py with NOTIFY defined: the stand-ins drive
notify and ack, and the k-th event stands for request k. It runs dstStalled
and srcAway, and pins the same src BFM defect.

srcPoll is left out because of a second defect. notify_ack_channel's
setExternalEvent() stores the event in m_channel_notify_event_ptr, but
notify() notifies only its own m_channel_notify_event, so a receiver that
waits on the shared event for isActive() never wakes. The bench pins the
same defect in its g11_poll rows.
"""

from test_push_ack_reset_probe import PROBE_SRC, main

if __name__ == '__main__':
    main('notify', '#define NOTIFY 1\n' + PROBE_SRC, ['dstStalled', 'srcAway'])
