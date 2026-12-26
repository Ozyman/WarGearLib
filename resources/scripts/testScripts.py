import sys
#sys.path.append('//BHO/data/wargear development/scripts/')
import WarGear
reload(WarGear)
wgmap = WarGear.WGMap()
wgmap.loadMapFromFile('//BHO/data/wargear development/scripts/Simple Board 1(2).xml')
wgmap.printMap()
