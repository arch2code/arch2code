#!/usr/bin/env python3
"""A generated region naming a --section its template does not handle stops
generation with an error.

The test reads the templates: map of config/project.yaml, loads each Python
template the way the renderer does, and renders it with --section=noSuchSection
and no project or block data. Each template must raise ValueError naming the
section and the template before it reads either.
"""

import argparse
import importlib.util
import os
import sys

import yaml

test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

BAD_SECTION = 'noSuchSection'
# Templates rendered outside any generated region, with args that carry no section.
NOT_REGION_RENDERED = {
    'scaffold': 'newModule renders it with its own command-line args',
    'connectionHeader': 'docgen.makeDoc renders it with args None',
}


def unhandledSections(projectYaml, a2cRoot):
    """Map each template of projectYaml that accepts an unknown section to what it did."""
    with open(projectYaml) as f:
        templates = yaml.safe_load(f)['templates']
    failures = {}
    for name, path in templates.items():
        path = path.replace('$a2c', a2cRoot)
        # A Jinja template has no section argument to check.
        if os.path.splitext(path)[1] != '.py' or name in NOT_REGION_RENDERED:
            continue
        spec = importlib.util.spec_from_file_location(os.path.splitext(path)[0], path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        args = argparse.Namespace(template=name, section=BAD_SECTION, sectionindent=0)
        try:
            out = module.render(args, None, None)
            failures[name] = f'returned {out!r}'
        except ValueError as e:
            if f"'{BAD_SECTION}'" not in str(e) or f"'{name}'" not in str(e):
                failures[name] = f'ValueError without the section and template names: {e}'
        except SystemExit as e:
            failures[name] = f'exited with {e.code!r}'
        except Exception as e:
            failures[name] = f'{type(e).__name__}: {e}'
    return failures


def check(projectYaml, a2cRoot):
    failures = unhandledSections(projectYaml, a2cRoot)
    for name, what in sorted(failures.items()):
        print(f"FAIL {name}: --section={BAD_SECTION} must raise ValueError naming the section "
              f"and the template before reading prj or data; it {what}")
    if failures:
        sys.exit(1)
    print(f"PASS every Python template in {projectYaml} rejects an unknown section")


if __name__ == '__main__':
    check(os.path.join(base_dir, 'config', 'project.yaml'), base_dir)
