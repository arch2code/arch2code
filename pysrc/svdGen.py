"""CMSIS-SVD register description: one file for the design's address map,
written from getRegisterMapView through the svd template."""

import os

from pysrc.arch2codeHelper import printError, warningAndErrorReport
from pysrc.renderer import renderer


def svdGen(prj, outDir):
    view = prj.getRegisterMapView()
    if not view['instances']:
        printError(f"Design '{view['project']}' has no firmware-visible register or memory in its design tree, "
                   f"so there is no SVD file to write.")
        exit(warningAndErrorReport())
    text = renderer(prj).render('svd', {'args': None, 'prj': prj, 'block': view})
    os.makedirs(outDir, exist_ok=True)
    with open(os.path.join(outDir, f"{view['project']}.svd"), 'w') as f:
        f.write(text)
