import pysrc.intf_gen_utils as intf_gen_utils
# args from generator line
# prj object
# data set dict
def render(args, prj, data):
    out = []
    # Per-context RTL output directory (relative to the rtl.f location) is
    # precomputed by the projectOpen view (getContextData/_contextRtlDirs) so
    # that cross-project contexts resolve to the owning child's rtl/ output
    # rather than its yaml source tree. The template only formats these dirs.
    contextRtlDir = data['contextRtlDir']
    rtlOutputContexts = data['rtlOutputContexts']
    # The a2c library's SV names its interface types through `A2C_IF
    # (common/systemVerilog/a2c_if_names.svh), whose default follows the
    # default of svInterfaceNames; a project with the other value gets its
    # define here.
    mode = prj.config.getConfig('SVINTERFACENAMES', failOk=True)
    if mode and mode != intf_gen_utils.SV_INTERFACE_NAMES_DEFAULT:
        out.append('+define+A2C_LEGACY_IF_NAMES' if mode == 'legacy' else '+define+A2C_NS_IF_NAMES')
    incdirs = dict()
    for context in data['compileContexts']:
        if context not in rtlOutputContexts:
            continue
        relDir = contextRtlDir[context]
        incName = '.' if relDir == '.' else './' + relDir
        incdirs[incName] = incName
    for incdir, incdirName in incdirs.items():
        # +incdir+ resolves `include of package and svh bodies; A2C_SV_FILES
        # selects the modules.
        out.append(f'+incdir+{incdirName}')

    for context in data['includeFiles'].get('package_sv', list()):
        # Emit only packages in the compile closure; a referenced child
        # project's standalone harness context sits outside it unless a
        # reachable context includes it. The DB-wide package map keeps order stable.
        if context not in data['compileContexts']:
            continue
        relDir = contextRtlDir[context]
        prefix = '' if relDir == '.' else relDir + '/'
        packageName = data['includeFiles']['package_sv'][context]['baseName']
        out.append(f"{prefix}{packageName}")
    return '\n'.join(out)
