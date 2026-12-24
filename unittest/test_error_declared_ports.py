#!/usr/bin/env python3
"""
Test DB-time error handling for bottom-up block ports declarations.

These tests verify that invalid blocks.<block>.ports declarations fail during
database creation, before generator view assembly, and that make db warns on a
ports: list that only repeats the block's connections.
"""

import os
import shutil
import subprocess
import sys
import tempfile


test_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(test_dir)


def create_test_files(arch_content):
    arch_fd, arch_path = tempfile.mkstemp(
        suffix='.yaml', prefix='declared_ports_', dir=test_dir)
    os.close(arch_fd)
    with open(arch_path, 'w') as f:
        f.write(arch_content)

    project_content = f"""projectName: declared_ports_error_test
yamlFormat: 2
migrateLevel: 1
topInstance: uTop

dirs:
  root: ..

projectFiles:
  - {os.path.basename(arch_path)}
"""

    project_fd, project_path = tempfile.mkstemp(
        suffix='_project.yaml', prefix='declared_ports_proj_', dir=test_dir)
    os.close(project_fd)
    with open(project_path, 'w') as f:
        f.write(project_content)

    return project_path, arch_path


def test_error_case(yaml_content, expected_patterns, test_name):
    print(f"\n{'='*70}")
    print(f"Test: {test_name}")
    print(f"{'='*70}")

    project_path, arch_path = create_test_files(yaml_content)
    db_path = tempfile.mktemp(suffix='.db', dir=test_dir)

    try:
        env = os.environ.copy()
        env['NO_COLOR'] = '1'
        result = subprocess.run(
            [sys.executable, os.path.join(base_dir, 'arch2code.py'),
             '-y', project_path, '--db', db_path],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=base_dir,
            env=env,
        )

        full_output = result.stdout + '\n' + result.stderr
        if result.returncode == 0:
            print("  FAIL: Build succeeded when it should have failed")
            return False

        if 'Traceback (most recent call last):' in full_output:
            print("  FAIL: Got Python stack trace instead of clean error")
            print("  " + "\n  ".join(full_output.split('\n')[:20]))
            return False

        missing = [
            pattern for pattern in expected_patterns
            if pattern.lower() not in full_output.lower()
        ]
        if missing:
            print(f"  FAIL: Missing expected patterns: {missing}")
            print("  " + "\n  ".join(full_output.split('\n')[:40]))
            return False

        print("  PASS: Got expected DB-time error")
        return True

    finally:
        for path in (project_path, arch_path, db_path):
            if path and os.path.exists(path):
                os.unlink(path)


BASE_YAML = """constants:
  WIDTH: {value: 8, desc: "Data width"}

types:
  data_t: {width: WIDTH, desc: "Data type"}

variables:
  data: {type: data_t, desc: "Data"}

structures:
  data_st:
    data: {}

interfaces:
  dataIf:
    interfaceType: rdy_vld
    desc: "Primary data interface"
    structures:
      - {structure: data_st, structureType: data_t}
  altDataIf:
    interfaceType: rdy_vld
    desc: "Alternate compatible data interface"
    structures:
      - {structure: data_st, structureType: data_t}
  reqIf:
    interfaceType: req_ack
    desc: "Different protocol interface"
    structures:
      - {structure: data_st, structureType: data_t}
      - {structure: data_st, structureType: rdata_t}

blocks:
  top: {desc: "Top block"}
  producer: {desc: "Producer block"}
  consumer:
    desc: "Consumer block"
    ports:
__CONSUMER_PORTS__

instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer}
  uConsumer: {container: top, instanceType: consumer}

connections:
__CONNECTIONS__
"""


def build_yaml(consumer_ports, connections):
    return (
        BASE_YAML
        .replace('__CONSUMER_PORTS__', consumer_ports.rstrip())
        .replace('__CONNECTIONS__', connections.rstrip())
    )


REPEATED_WARNING = "that only repeat what its connections give it"


def check_build(project_path, db_path, test_name, expect_warning):
    """Assert the project builds without a DB-time error, and warns about a
    repeated ports: list exactly when expect_warning is set."""
    print(f"\n{'='*70}")
    print(f"Test: {test_name}")
    print(f"{'='*70}")

    env = os.environ.copy()
    env['NO_COLOR'] = '1'
    result = subprocess.run(
        [sys.executable, os.path.join(base_dir, 'arch2code.py'),
         '-y', project_path, '--db', db_path],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=base_dir,
        env=env,
    )

    full_output = result.stdout + '\n' + result.stderr
    if result.returncode != 0:
        print("  FAIL: Build failed when it should have succeeded")
        print("  " + "\n  ".join(full_output.split('\n')[:40]))
        return False

    warned = REPEATED_WARNING in full_output
    if warned != expect_warning:
        expected = "a" if expect_warning else "no"
        print(f"  FAIL: Expected {expected} repeated-ports warning")
        print("  " + "\n  ".join(full_output.split('\n')[:40]))
        return False

    print(f"  PASS: Built with{'' if warned else ' no'} repeated-ports warning")
    return True


def test_success_case(yaml_content, test_name, expect_warning=False):
    """Assert the one-file project builds; see check_build."""
    project_path, arch_path = create_test_files(yaml_content)
    db_path = tempfile.mktemp(suffix='.db', dir=test_dir)
    try:
        return check_build(project_path, db_path, test_name, expect_warning)
    finally:
        for path in (project_path, arch_path, db_path):
            if path and os.path.exists(path):
                os.unlink(path)


def test_tree_case(files, project_file, test_name, expect_warning):
    """Write files, keyed by path relative to a fresh directory, and build
    project_file from it; see check_build."""
    work = tempfile.mkdtemp(prefix='declared_ports_tree_', dir=test_dir)
    try:
        for relPath, content in files.items():
            path = os.path.join(work, relPath)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w') as f:
                f.write(content.replace('__WORK__', work))
        return check_build(os.path.join(work, project_file),
                           os.path.join(work, 'tree.db'), test_name,
                           expect_warning)
    finally:
        shutil.rmtree(work)


def test_declared_port_without_inferred_source():
    yaml = build_yaml(
        "      missingPort: {interface: dataIf, direction: dst}",
        "  - {interface: dataIf, src: uProducer, srcport: outData, dst: uConsumer, dstport: inData}",
    )
    return test_error_case(
        yaml,
        ["declares port 'missingPort'", "no connection", "produces port"],
        "Declared port has no inferred producer",
    )


def test_partial_declaration_missing_connection_port():
    yaml = build_yaml(
        "      inData: {interface: dataIf, direction: dst}",
        """  - {interface: dataIf, src: uProducer, srcport: outData, dst: uConsumer, dstport: inData}
  - {interface: dataIf, src: uProducer, srcport: outAux, dst: uConsumer, dstport: auxData}""",
    )
    return test_error_case(
        yaml,
        ["partial ports", "omits port 'auxData'", "implied by connections"],
        "Partial declaration omits connection-derived port",
    )


def test_declared_interface_wrong_protocol():
    yaml = build_yaml(
        "      inData: {interface: reqIf, direction: dst}",
        "  - {interface: dataIf, src: uProducer, srcport: outData, dst: uConsumer, dstport: inData}",
    )
    return test_error_case(
        yaml,
        ["parent side", "child side", "same interface meta-protocol", "req_ack", "rdy_vld"],
        "Declared port interface has wrong protocol",
    )


def test_declared_direction_mismatch():
    yaml = build_yaml(
        "      inData: {interface: dataIf, direction: src}",
        "  - {interface: dataIf, src: uProducer, srcport: outData, dst: uConsumer, dstport: inData}",
    )
    return test_error_case(
        yaml,
        ["declares direction 'src'", "bound with direction 'dst'"],
        "Declared port direction disagrees with inferred direction",
    )


UNINSTANTIATED_YAML = """constants:
  WIDTH: {value: 8, desc: "Data width"}

types:
  data_t: {width: WIDTH, desc: "Data type"}

variables:
  data: {type: data_t, desc: "Data"}

structures:
  data_st:
    data: {}

interfaces:
  dataIf:
    interfaceType: rdy_vld
    desc: "Primary data interface"
    structures:
      - {structure: data_st, structureType: data_t}

blocks:
  top: {desc: "Top block"}
  exported:
    desc: "Reusable block exported for other projects; never instantiated here"
    ports:
      inData: {interface: dataIf, direction: dst}

instances:
  uTop: {container: top, instanceType: top}
"""


def test_uninstantiated_declared_ports_ok():
    # An explicit ports: declaration on a block with no instance in this
    # project is produced at a consumer's instantiation site, not here, so
    # port-production validation must be scoped out for it (no error).
    return test_success_case(
        UNINSTANTIATED_YAML,
        "Uninstantiated block with declared ports builds without error",
    )


CONNECTION = "  - {interface: dataIf, src: uProducer, srcport: outData, dst: uConsumer, dstport: inData}"


def test_repeated_ports_warn():
    # A desc changes nothing generated, so the list still only repeats.
    yaml = build_yaml(
        '      inData: {interface: dataIf, direction: dst, desc: "Consumer input"}',
        CONNECTION)
    return test_success_case(
        yaml, "A ports: list that repeats the connections warns",
        expect_warning=True)


def test_owns_ports_silences_warning():
    yaml = build_yaml("      inData: {interface: dataIf, direction: dst}", CONNECTION)
    yaml = yaml.replace('    ports:\n', '    ownsPorts: true\n    ports:\n', 1)
    return test_success_case(
        yaml, "ownsPorts: true silences the repeated-ports warning")


def hasUvmConsumer(yaml):
    # The UVM testbench drives the block's HDL wrapper, so a hasUvm block is
    # hasVl and has a clock with a reset.
    return yaml.replace(
        '    desc: "Consumer block"\n',
        '    desc: "Consumer block"\n    hasVl: true\n    hasUvm: true\n'
        '    clocks: {clk: {default: true, period: 1, timeUnit: ns}}\n'
        '    resets: {rst_n: {clock: clk}}\n', 1)


def test_has_uvm_does_not_warn():
    # A hasUvm block must declare ports:, so a list that repeats the
    # connections is not a warning.
    yaml = hasUvmConsumer(build_yaml("      inData: {interface: dataIf, direction: dst}", CONNECTION))
    return test_success_case(
        yaml, "A hasUvm block whose ports: repeat its connections does not warn")


def test_has_uvm_owns_ports_harmless():
    yaml = hasUvmConsumer(build_yaml("      inData: {interface: dataIf, direction: dst}", CONNECTION))
    yaml = yaml.replace('    ports:\n', '    ownsPorts: true\n    ports:\n', 1)
    return test_success_case(
        yaml, "ownsPorts: true on a hasUvm block builds without a warning")


def test_backpressure_row_does_not_warn():
    yaml = build_yaml(
        "      inData: {interface: dataIf, direction: dst, backpressure: false}",
        CONNECTION)
    return test_success_case(
        yaml, "A port that sets its own backpressure does not warn")


def test_clock_row_does_not_warn():
    yaml = build_yaml(
        "      inData: {interface: dataIf, direction: dst, clock: clk}",
        CONNECTION)
    yaml = yaml.replace(
        '    desc: "Consumer block"\n',
        '    desc: "Consumer block"\n    clocks: {clk: {desc: "Consumer clock"}}\n', 1)
    return test_success_case(
        yaml, "A port that sets its own clock does not warn")


def test_adapted_interface_does_not_warn():
    yaml = build_yaml("      inData: {interface: altDataIf, direction: dst}", CONNECTION)
    return test_success_case(
        yaml, "A port adapted to another interface does not warn")


def test_owns_ports_without_ports_rejected():
    yaml = build_yaml("      inData: {interface: dataIf, direction: dst}", CONNECTION)
    yaml = yaml.replace(
        '  producer: {desc: "Producer block"}',
        '  producer: {desc: "Producer block", ownsPorts: true}', 1)
    return test_error_case(
        yaml,
        ["block 'producer' sets ownsPorts: true but declares no ports:"],
        "ownsPorts without ports: is rejected",
    )


def test_one_instance_adapted_does_not_warn():
    # The first connection gives inData its interface; the second adapts it.
    yaml = build_yaml(
        "      inData: {interface: dataIf, direction: dst}",
        "  - {interface: dataIf, src: uProducer, srcport: out1, dst: uConsumer, dstport: inData}\n"
        "  - {interface: altDataIf, src: uProducer, srcport: out2, dst: uC2, dstport: inData}")
    yaml = yaml.replace(
        '  uConsumer: {container: top, instanceType: consumer}\n',
        '  uConsumer: {container: top, instanceType: consumer}\n'
        '  uC2: {container: top, instanceType: consumer}\n', 1)
    return test_success_case(
        yaml, "One instance on an adapted interface keeps the list")


PARAM_PREAMBLE = """ipParameters:
  constants:
    W: {value: 8, maxValue: 16, desc: "Data width"}
  types:
    w_t: {width: W, desc: "Data type"}

structures:
  w_st:
    data: {varType: w_t, desc: "Data"}

interfaces:
  wIf:
    interfaceType: rdy_vld
    desc: "Parameterized data interface"
    structures:
      - {structure: w_st, structureType: data_t}
"""

# Two instances of one parameterizable block joined by a parameterized
# interface, both bound with literals. __VARIANT_B__ selects uB's variant.
PARAM_YAML = PARAM_PREAMBLE + """
blocks:
  top: {desc: "Top block", hasRtl: false}
  stage:
    desc: "Parameterized stage"
    params: [W]
    hasRtl: false
    ports:
      in:  {interface: wIf, direction: dst}
      out: {interface: wIf, direction: src}

parameters:
  stage:
    v: {W: 8}
    w: {W: 8}

instances:
  uTop: {container: top, instanceType: top}
  uA: {container: top, instanceType: stage, variant: v}
  uB: {container: top, instanceType: stage, variant: __VARIANT_B__}

connections:
  - {interface: wIf, src: uA, srcport: out, dst: uB, dstport: in}
"""


def test_same_config_warns():
    return test_success_case(
        PARAM_YAML.replace('__VARIANT_B__', 'v'),
        "Ends at one Config repeat the connection and warn",
        expect_warning=True)


def test_coarse_miss_equal_literals_does_not_warn():
    # Equal literals under two variant names bind directly, so this list only
    # repeats the connection. The check compares variants, not values, and
    # misses it: a documented miss, never a false warning.
    return test_success_case(
        PARAM_YAML.replace('__VARIANT_B__', 'w'),
        "Equal literals under two variants are a documented miss")


# uA binds W as a literal and uB takes it from the container, so the two ends
# spell different Configs and uA's port is adapted, as in examples/xif.
ADAPTED_CONFIG_YAML = PARAM_PREAMBLE + """
blocks:
  top: {desc: "Top block", hasRtl: false}
  wrap:
    desc: "Parameterized container"
    params: [W]
    hasRtl: false
  stage:
    desc: "Parameterized stage"
    params: [W]
    hasRtl: false
    ports:
      in:  {interface: wIf, direction: dst}
      out: {interface: wIf, direction: src}

parameters:
  wrap:
    use: {W: 8}
  stage:
    lit: {W: 8}
    sourced: {W: {containerParam: W}}

instances:
  uTop: {container: top, instanceType: top}
  uWrap: {container: top, instanceType: wrap, variant: use}
  uA: {container: wrap, instanceType: stage, variant: lit}
  uB: {container: wrap, instanceType: stage, variant: sourced}

connections:
  - {interface: wIf, src: uA, srcport: out, dst: uB, dstport: in}
"""


def test_adapted_config_does_not_warn():
    return test_success_case(
        ADAPTED_CONFIG_YAML,
        "A port adapted to a container-sourced Config does not warn")


# A connection map from a parameterized container's boundary into a child
# whose port is declared. The container's own Config types the boundary.
CONNECTION_MAP_YAML = PARAM_PREAMBLE + """
blocks:
  top: {desc: "Top block", hasRtl: false}
  src:
    desc: "Parameterized producer"
    params: [W]
    hasRtl: false
  wrap:
    desc: "Parameterized container"
    params: [W]
    hasRtl: false
  stage:
    desc: "Parameterized stage"
    params: [W]
    hasRtl: false
    ports:
      in: {interface: wIf, direction: dst}

parameters:
  src:
    v: {W: 8}
  wrap:
    use: {W: 8}
  stage:
    lit: {W: 8}

instances:
  uTop: {container: top, instanceType: top}
  uSrc: {container: top, instanceType: src, variant: v}
  uWrap: {container: top, instanceType: wrap, variant: use}
  uS: {container: wrap, instanceType: stage, variant: lit}

connections:
  - {interface: wIf, src: uSrc, srcport: out, dst: uWrap, dstport: in}

connectionMaps:
  - {interface: wIf, block: wrap, port: in, direction: dst, instance: uS, instancePort: in}
"""


def test_connection_map_param_port_does_not_warn():
    return test_success_case(
        CONNECTION_MAP_YAML,
        "A declared child port behind a parameterized connection map does not warn")


DATA_IF_YAML = """constants:
  WIDTH: {value: 8, desc: "Data width"}
types:
  data_t: {width: WIDTH, desc: "Data type"}
structures:
  data_st:
    data: {varType: data_t, desc: "Data"}
interfaces:
  dataIf:
    interfaceType: rdy_vld
    desc: "Primary data interface"
    structures:
      - {structure: data_st, structureType: data_t}
"""

# ipProj declares ipBlk and never instantiates it. topProj instantiates it with
# a connection that repeats its ports: list.
FOREIGN_TREE = {
    'ipProj/yaml/ipProject.yaml': """projectName: ipProj
migrateLevel: 1
projectFiles:
  - ip.yaml
dirs:
  root: ..
fileGeneration:
  template: none
""",
    'ipProj/yaml/ip.yaml': DATA_IF_YAML + """
blocks:
  ipBlk:
    desc: "Reusable block another project instantiates"
    ports:
      inData: {interface: dataIf, direction: dst}
""",
    'top/yaml/topProject.yaml': """yamlFormat: 2
migrateLevel: 1
projectName: topProj
projectFiles:
  - ../../ipProj/yaml/ipProject.yaml
  - top.yaml
topInstance: uTop
dirs:
  root: ..
fileGeneration:
  template: none
""",
    'top/yaml/top.yaml': """include:
  - ../../ipProj/yaml/ip.yaml
blocks:
  top: {desc: "Top block"}
  producer: {desc: "Producer block"}
instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer}
  uIp: {container: top, instanceType: ipBlk}
connections:
  - {interface: dataIf, src: uProducer, srcport: outData, dst: uIp, dstport: inData}
""",
}


def test_foreign_block_does_not_warn():
    return test_tree_case(
        FOREIGN_TREE, 'top/yaml/topProject.yaml',
        "A block another project owns does not warn in its consumer", False)


# The only connection to inData comes from a postProcess script, so its row
# carries the _global context. The shipped post-parse scripts stay listed
# because a project's postProcess: replaces the base list.
GLOBAL_TREE = {
    'project.yaml': f"""projectName: globalConn
yamlFormat: 2
migrateLevel: 1
topInstance: uTop
dirs:
  root: .
projectFiles:
  - arch.yaml
postProcess:
  - {base_dir}/config/postParseRegisterPorts.py
  - {base_dir}/config/postParseChecks.py
  - __WORK__/addConnection.py
""",
    'addConnection.py': """def postProcess(prj):
    return {'connections': [{'interface': 'dataIf', 'src': 'uProducer', 'srcport': 'outData',
                             'dst': 'uConsumer', 'dstport': 'inData'}]}
""",
    'arch.yaml': DATA_IF_YAML + """
blocks:
  top: {desc: "Top block"}
  producer: {desc: "Producer block"}
  consumer:
    desc: "Consumer block"
    ports:
      inData: {interface: dataIf, direction: dst}
instances:
  uTop: {container: top, instanceType: top}
  uProducer: {container: top, instanceType: producer}
  uConsumer: {container: top, instanceType: consumer}
""",
}


def test_global_connection_does_not_warn():
    return test_tree_case(
        GLOBAL_TREE, 'project.yaml',
        "A port only a synthesised connection reaches does not warn", False)


def run_all_tests():
    print("\n" + "="*70)
    print("TESTING ERROR HANDLING: Bottom-Up Declared Ports")
    print("="*70)

    tests = [
        test_declared_port_without_inferred_source,
        test_partial_declaration_missing_connection_port,
        test_declared_interface_wrong_protocol,
        test_declared_direction_mismatch,
        test_uninstantiated_declared_ports_ok,
        test_repeated_ports_warn,
        test_owns_ports_silences_warning,
        test_has_uvm_does_not_warn,
        test_has_uvm_owns_ports_harmless,
        test_backpressure_row_does_not_warn,
        test_clock_row_does_not_warn,
        test_adapted_interface_does_not_warn,
        test_owns_ports_without_ports_rejected,
        test_one_instance_adapted_does_not_warn,
        test_same_config_warns,
        test_coarse_miss_equal_literals_does_not_warn,
        test_adapted_config_does_not_warn,
        test_connection_map_param_port_does_not_warn,
        test_foreign_block_does_not_warn,
        test_global_connection_does_not_warn,
    ]

    results = []
    for test_func in tests:
        try:
            results.append((test_func.__name__, test_func()))
        except Exception as e:
            print(f"\n  EXCEPTION in {test_func.__name__}: {e}")
            results.append((test_func.__name__, False))

    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    passed = sum(1 for _, result in results if result)
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"  {status}: {test_name}")
    print(f"\n  Passed: {passed}/{len(results)}")
    return 0 if passed == len(results) else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
