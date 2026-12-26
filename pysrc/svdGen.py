"""CMSIS-SVD register description: one file for the design's address map,
written from getRegisterMapView through the svd template."""

import os

from pysrc.arch2codeHelper import printError, warningAndErrorReport
from pysrc.renderer import renderer


def svdGen(prj, outDir):
    view = prj.getRegisterMapView()
    # The SVD gives no peripheral to an instance that holds only memories.
    if not any(inst['registers'] for inst in view['instances']):
        printError(f"Design '{view['project']}' has no firmware-visible register in its design tree, so there "
                   f"is no SVD file to write. An instance that holds only memories gets no SVD peripheral; "
                   f"the C headers give its base address.")
        exit(warningAndErrorReport())
    text = renderer(prj).render('svd', {'args': None, 'prj': prj, 'block': view})
    os.makedirs(outDir, exist_ok=True)
    with open(os.path.join(outDir, f"{view['project']}.svd"), 'w') as f:
        f.write(text)
