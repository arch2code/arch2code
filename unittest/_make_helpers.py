"""Environment for a make the unit tests start as if from a shell."""

import os
import re

# An outer make running the suite would otherwise pass its jobserver, flags
# and command-line variables down to the test's own make.
SUBMAKE_VARS = ('MAKELEVEL', 'MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES')


def shell_make_env():
    env = {k: v for k, v in os.environ.items() if k not in SUBMAKE_VARS}
    env['NO_COLOR'] = '1'
    return env


def with_scripts(output):
    """A dry run's output with each `/bin/sh <script>` line replaced by the script.

    A recipe whose command could pass /bin/sh -c more than 128 KiB (the VCS
    sc_model and link, the xrun snapshot, the sccom link) writes the command to
    a script with $(file) and runs `/bin/sh <script>`. `make -n` still expands
    $(file), so the script holds the command the recipe would run."""
    lines = []
    for line in output.splitlines():
        match = re.fullmatch(r'/bin/sh (\S+\.sh)', line.strip())
        if match and os.path.isfile(match.group(1)):
            with open(match.group(1)) as f:
                lines.append(f.read().rstrip('\n'))
        else:
            lines.append(line)
    return '\n'.join(lines) + '\n'
