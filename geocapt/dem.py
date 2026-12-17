# -*- coding: utf-8 -*-

"""
***************************************************************************
*                                                                         *
*   This program is free software; you can redistribute it and/or modify  *
*   it under the terms of the GNU General Public License as published by  *
*   the Free Software Foundation; either version 2 of the License, or     *
*   (at your option) any later version.                                   *
*                                                                         *
***************************************************************************
"""
__author__ = 'Leandro França'
__date__ = '2021-11-05'
__copyright__ = '(C) 2021, Leandro França'

# Digital Elevation Model

import json
from pathlib import Path

# Static tile identifiers, separate from executable Python.
_tiles = json.loads(Path(__file__).with_name('dem_tiles.json').read_bytes())
FABDEM_tiles = _tiles['FABDEM_tiles']
GMTED_tiles = _tiles['GMTED_tiles']
ANADEM_tiles = _tiles['ANADEM_tiles']
COPDEM30_tiles = _tiles['COPDEM30_tiles']
SRTM_tiles = _tiles['SRTM_tiles']
