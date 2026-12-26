from xml.dom.minidom import parse, Document
import random
import re
from PIL import Image
from math import floor
import string

# to use this file, in IDLE:
'''
import sys
sys.path.append('//BHO/data/wargear development/scripts/')
import WGLib
WGLib.run()
'''
# to rerun after code changes
'''
reload(WGLib)
WGLib.run()
'''

# TODO: convert to library
#       move some useful anchor elements to a global instance with 
#            getter so they can be cached, instead of having to 
#            search the DOM for them.



class WGMap:
  """load, save, store and access a WarGear map"""

  def __init__(self):
    self.DOM = None
    
  def saveMapToFile(self, filePath):
    fileHandle = open(filePath,'w')
    #print "DOM: ",self.DOM.toxml()
    fileHandle.write(self.DOM.toxml())
    fileHandle.close()

  def loadMapFromFile(self, filePath):
    """Fills in the WGMap state from a file"""
    fileHandle = open(filePath)    
    self.DOM = parse(fileHandle)    

  def printDOM(self):
    """Prints the state of the DOM to stdout"""
    print self.DOM.toxml()

  def setBoardName(self, boardName):
    self.DOM.getElementsByTagName("board")[0].setAttribute("boardname",str(boardName))

  def createBoard(self, boardName, versionMaj="1", versionMin="0", minPlayers="2",
                  maxPlayers="16", 
                  availablePlayers="2,3,4,5,7,8,9,10,12,13,14,15,16", 
                  gameplayType="Turn Based"):
    '''all arguments are strings'''
    #self.DOM = Document()
    newWGXMLElement = self.DOM.createElement("WarGearXML")
    self.DOM.appendChild(newWGXMLElement)

    newBoardElement = self.DOM.createElement("board")
    newBoardElement.setAttribute("boardname",str(boardName))
    newBoardElement.setAttribute("version_major",str(versionMaj))
    newBoardElement.setAttribute("version_minor",str(versionMin))
    newBoardElement.setAttribute("min_players",str(minPlayers))
    newBoardElement.setAttribute("max_players",str(maxPlayers))
    newBoardElement.setAttribute("available_players",str(availablePlayers))
    newBoardElement.setAttribute("gameplay_type",str(gameplayType))

    newWGXMLElement.appendChild(newBoardElement)
    
    
      

# todo, check findNeighbors() to take into account one-way borders
  def checkOneTerritoryCanReachAll(self, territoryID=None):
    # initial setup 
    #self.printDOM()
    if territoryID == None:
      territoryID = self.DOM.getElementsByTagName("territory")[0].getAttribute("tid")
    #print "territoryID",territoryID
    territoriesReached = set(territoryID)
    #print "territoriesReached",territoriesReached
    territoriesToCheck = set() #territories that have neighbors we may not have looked at yet

    # account for neighbors of first territory
    territoriesToCheck |= self.findNeighborIDsFromID(territoryID)

    #print "territoriesToCheck", territoriesToCheck
    while len(territoriesToCheck) > 0:
      # get a territory to check/reach
      territoryID = territoriesToCheck.pop()
      #print "looking at",territoryID
      # find all of it's neighbors
      neighbors = self.findNeighborIDsFromID(territoryID)
      #print "neighbors", neighbors
      # add any newly available territories
      territoriesToCheck |= (neighbors - territoriesReached)
      #print "territoriesToCheck", territoriesToCheck
      
      territoriesReached.add(territoryID)
   
    # get a set of all the territory ID
    allTerritories = set()
    for territory in  self.DOM.getElementsByTagName("territory"):
      allTerritories.add(territory.getAttribute("tid"))

    #print "allTerritories",allTerritories
    #print "territoriesReached",territoriesReached
    if allTerritories == territoriesReached:
      return True
    else:
      return False
  
  def deleteTerritoryByName(self, territoryName):
    for territory in self.DOM.getElementsByTagName("territory"):
      if (territory.getAttribute("name") == territoryName):
        return self.deleteTerritory(territory.getAttribute("tid"))
    return False

  def deleteTerritory(self, territoryID):
    ''' 
     deletes a territory from the XML, includes relevant borders, 
     and removes itself from continents

     returns false if the territoryID was not found, true otherwise
    '''

    # delete the territory element from the DOM
    found = False
    for territoryElement in self.DOM.getElementsByTagName("territory"):
      if (territoryElement.getAttribute("tid") == territoryID):
        found = True
        territoryElement.parentNode.removeChild(territoryElement)
        territoryElement.unlink()
   
    if not found:
      return False
    # todo: move this to a function
    # find borders that include this territoryID, and remove them
    for borderElement in self.DOM.getElementsByTagName("border"):
      if (borderElement.getAttribute("fromid") == territoryID or 
        borderElement.getAttribute("toid") == territoryID):
        borderElement.parentNode.removeChild(borderElement)
        borderElement.unlink()

    # todo: move this to a function
    # remove this territoryID from all continent member lists
    # remove the continent if there are no longer any territories in it.
    for continentElement in self.DOM.getElementsByTagName("continent"):
      memberList = set()
      #print territoryID,"c:",continentElement.getAttribute("name")," m:",continentElement.getAttribute("members")
      for memberID in continentElement.getAttribute("members").split(','):
        #print "for",continentElement.getAttribute("name"),"looking at",memberID
        #print territoryID,memberID
        if memberID != territoryID:
          memberList.add(memberID)
      memberListString = ",".join(memberList)
      continentElement.setAttribute("members",str(memberListString))
    return True


  # what is the smallest continent that this territory is a member of.
  def minContinentSize(self, territoryName):
    minCS = 999999  #ugly hack
    tid = self.getTerritoryIDFromName(territoryName)
    for continent in self.DOM.getElementsByTagName("continent"):
      if tid in continent.getAttribute("members").split(','):
        size = len(continent.getAttribute("members").split(','))
        if (size < minCS):
          minCS = size
    return minCS

  '''
  def minContinentSize(self):
    minCS = len(self.DOM.getElementsByTagName("continent").getAttribute("members").split(','))
    for continent in self.DOM.getElementsByTagName("continent"):
      size = len(continent.getAttribute("members").split(','))
      if (size < minCS):
        minCS = size
    return minCS

  def maxContinentSize(self):
    maxCS = 0
    for continent in self.DOM.getElementsByTagName("continent"):
      size = len(continent.getAttribute("members").split(','))
      if (size > maxCS):
        maxCS = size
    return maxCS
  '''

  def getTerritoryIDFromName(self, territoryName):
    for territory in self.DOM.getElementsByTagName("territory"):
      # print territory.getAttribute("name"),territoryName
      if (territory.getAttribute("name") == territoryName):
        return territory.getAttribute("tid")
    return None
        
        

  def findTerritoryBorders(self, territoryElement):
    territoryID = territoryElement.getAttribute("tid")
    borders = self.DOM.getElementsByTagName("border")

    tb = []
    for border in borders:
      if (territoryID == border.getAttribute("fromid")):
        tb.append(border)
      if (territoryID == border.getAttribute("toid")):
        tb.append(border)
    return tb
          
  def getTerritoryElementByName(self, name):
    for territory in self.DOM.getElementsByTagName("territory"):
      if territory.getAttribute("name") == name:
        return territory
    return None

  def getTerritoryElementById(self, tid):
    for territory in self.DOM.getElementsByTagName("territory"):
      if territory.getAttribute("tid") == tid:
        return territory
    return None
    

  def findNeighbors(self, territoryElement, direction="either", neighborRegex=".*"):
    '''direction is "to", "from", or "either" '''
    territoryID = territoryElement.getAttribute("tid")
    return self.findNeighborsFromID(territoryID,direction, neighborRegex)

  def findNeighborIDsFromID(self, territoryID, direction="either", neighborRegex=".*"):

    neighborIDs = set()
    for neighbor in self.findNeighborsFromID(territoryID, direction, neighborRegex):
      neighborIDs.add(neighbor.getAttribute("tid"))

    return neighborIDs


  # todo: check that direction works.  We are not looking at 'one-way' vs. 'two-way'
  def findNeighborsFromID(self, territoryID, direction="either", neighborRegex=".*"):
    '''direction is "to", "from", or "either" '''
    borders = self.DOM.getElementsByTagName("border")
    #print "finding neighbors for", territoryID
    neighbors = set()
    for border in borders:
      #print "border",border
      if territoryID == border.getAttribute("fromid"):
        #print "looking for t:",border.getAttribute("toid")
        neighbor = self.getTerritoryElementById(border.getAttribute("toid"))
        #print "comparing:",neighborRegex,neighbor.getAttribute("name")
        if ((direction == "either" or direction == "from") and None != re.search(neighborRegex,neighbor.getAttribute("name"))):
          neighbors.add(neighbor)
      if territoryID == border.getAttribute("toid"):
        #print "looking for f:",border.getAttribute("fromid")
        neighbor = self.getTerritoryElementById(border.getAttribute("fromid"))
        #print "comparing:",neighborRegex,neighbor.getAttribute("name")
        if ((direction == "either" or direction == "to") and None != re.search(neighborRegex,neighbor.getAttribute("name"))):
          neighbors.add(neighbor)
    return neighbors

  def addBorder(self, fromid, toid, direction = "Two-way", 
                type = "Default", ftattackmod = "0",
                ftdefendmod="0", tfattackmod="0",
                tfdefendmod="0", ftattackmin="0",
                ftdefendmin="0", tfattackmin="0", 
                tfdefendmin="0"):
    '''
       a "borders" element is created if it does not already exist
    '''
    newBorderElement = self.DOM.createElement("border")
    newBorderElement.setAttribute("fromid",str(fromid))
    newBorderElement.setAttribute("toid",str(toid))
    newBorderElement.setAttribute("direction",str(direction))
    newBorderElement.setAttribute("type",str(type))
    newBorderElement.setAttribute("ftattackmod",str(ftattackmod))
    newBorderElement.setAttribute("ftdefendmod",str(ftdefendmod))
    newBorderElement.setAttribute("tfattackmod",str(tfattackmod))
    newBorderElement.setAttribute("ftdefendmod",str(ftdefendmod))
    newBorderElement.setAttribute("ftattackmin",str(ftattackmin))
    newBorderElement.setAttribute("ftdefendmin",str(ftdefendmin))
    newBorderElement.setAttribute("tfattackmin",str(tfattackmin))
    newBorderElement.setAttribute("tfdefendmin",str(tfdefendmin))

    bordersElements = self.DOM.getElementsByTagName("borders")
    if (bordersElements == None):
      bordersElement = self.DOM.createElement("borders")
      bordersElement.appendChild(newBorderElement)
      self.DOM.getElementsByTagName("board")[0].appendChild(bordersElement)
    else:
      bordersElements[0].appendChild(newBorderElement)


# <territory max_units="" name="0.1" tid="0" xpos="10" ypos="30"/><territory max_units="" name="0.2" tid="0" xpos="10" ypos="50"/>

  # todo create a territories tag if one does not exist already.
  def addTerritory(self, name, xpos, ypos, maxUnits = ""):
    #import pdb; pdb.set_trace()

    # get max tid (or 0) & start at one greater
    maxTID = 0
    for territory in self.DOM.getElementsByTagName("territory"):
      if (maxTID <1+ int(territory.getAttribute("tid"))):
        maxTID = 1+int(territory.getAttribute("tid"))

    newTerritoryElement = self.DOM.createElement("territory")
    newTerritoryElement.setAttribute("name",str(name))
    newTerritoryElement.setAttribute("xpos",str(xpos))
    newTerritoryElement.setAttribute("ypos",str(ypos))
    newTerritoryElement.setAttribute("max_units",str(maxUnits))
    newTerritoryElement.setAttribute("tid",str(maxTID))

    territoriesElements = self.DOM.getElementsByTagName("territories")
    if (territoriesElements.length == 0):
      territoriesElement = self.DOM.createElement("territories")
      territoriesElement.appendChild(newTerritoryElement)
      self.DOM.getElementsByTagName("board")[0].appendChild(territoriesElements)
    else:
      territoriesElements[0].appendChild(newTerritoryElement)

  def addContinentFromElements(self, continentName, territoryElementList, bonus=1):
    '''territoryElementList is the list of members'''
    boardID = self.DOM.getElementsByTagName("board")[0].getAttribute("boardid")

    territoryIDList = []
    for territoryElement in territoryElementList:
      territoryIDList.append(territoryElement.getAttribute("tid"))
    territoryIDsString = ",".join(territoryIDList)
    self.addContinent(continentName,territoryIDsString, bonus)

  def addContinent(self, continentName, memberIDsString, bonus=1):
    '''
       a "continents" element is created if it does not already exist
    '''
    newContinentElement = self.DOM.createElement("continent")
    newContinentElement.setAttribute("boardid",str(
        self.DOM.getElementsByTagName("board")[0].getAttribute("boardid")))
    newContinentElement.setAttribute("name",str(continentName))
    newContinentElement.setAttribute("bonus",str(bonus))
    newContinentElement.setAttribute("members",str(memberIDsString))

    continentsElements = self.DOM.getElementsByTagName("continents")
#    print "adding continent",str(newContinentElement)
    if (continentsElements == None):
      continentsElement = self.DOM.createElement("continents")
      continentsElement.appendChild(newContinentElement)
      self.DOM.getElementsByTagName("board")[0].appendChild(continentsElement)
    else:
      continentsElements[0].appendChild(newContinentElement)


  # todo: cache this?
  # returns a dict w/ key=territoryName & value=count of their borders
  def getBorderCounts(self, direction="Two-way"):
    borderCounts = {}
    for territoryElement in self.DOM.getElementsByTagName("territory"):
      territoryName = territoryElement.getAttribute("name")
      territoryID = territoryElement.getAttribute("tid")

      borderCounts[territoryName] = 0

      for borderElement in self.DOM.getElementsByTagName("border"):
        if borderElement.getAttribute("toid") == territoryID:
          borderCounts[territoryName] += 1
        if borderElement.getAttribute("fromid") == territoryID:
          borderCounts[territoryName] += 1

    return borderCounts

  # todo: cache this?
  # returns a dict w/ key=territoryName & value=count of their bonu
  def getBorderCounts(self, direction="Two-way"):
    borderCounts = {}
    for territoryElement in self.DOM.getElementsByTagName("territory"):
      territoryName = territoryElement.getAttribute("name")
      territoryID = territoryElement.getAttribute("tid")

      borderCounts[territoryName] = 0

      for borderElement in self.DOM.getElementsByTagName("border"):
        if borderElement.getAttribute("toid") == territoryID:
          borderCounts[territoryName] += 1
        if borderElement.getAttribute("fromid") == territoryID:
          borderCounts[territoryName] += 1

    return borderCounts


  # returns the territoryName with the most borders & number of borders
  # note: in the case of a tie, one of the winners will be returned arbitrarely
  # note: one directional borders are not supported
  # todo: see notes
  def getMostBorderedTerritory(self, direction="Two-way"):
    # count up the borders
    borderCounts = self.getBorderCounts(direction)
    # find the max
    returnName = ""
    maxBorders = 0
    for BName,BCount in borderCounts.iteritems():
      if BCount > maxBorders:
        returnName = BName
        maxBorders = BCount

    return returnName, maxBorders

  # returns the continentName with the largest bonus & that bonus
  # note: in the case of a tie, one of the winners will be returned arbitrarely
  def getLargestBonusContinent(self):
    
    maxBonus = int(self.DOM.getElementsByTagName("continent")[0].getAttribute("bonus"))
    returnName = self.DOM.getElementsByTagName("continent")[0].getAttribute("name")
    for continentElement in self.DOM.getElementsByTagName("continent"):
      bonus = int(continentElement.getAttribute("bonus"))
      if (bonus > maxBonus):
        maxBonus = bonus
        returnName = continentElement.getAttribute("name")

    return returnName,maxBonus

  # count how many territories have numBorders
  def countTerritoriesWithBorders(self, numBorders, direction="Two-way"):
    borderCounts = self.getBorderCounts(direction)
    count = 0;
    for BName,BCount in borderCounts.iteritems():
      if (BCount == numBorders):
        count += 1

    return count;

  # count how many continents have numBonus
  def countContinentsWithBonus(self, numBonus):
    count = 0;
    for continentElement in self.DOM.getElementsByTagName("continent"):
      #print "continent",continentElement.getAttribute("name")
      #print "bonus",continentElement.getAttribute("bonus")
      if (int(continentElement.getAttribute("bonus")) == numBonus):
        #print "found one with bonus=",numBonus
        count += 1

    return count;

       
  def printBorderDistributionTable(self):
    print "Distribution  of  Borders"
    print "-------------------------"
    print "# Borders | # Territories"

    maxBName, maxB = self.getMostBorderedTerritory()
    for ixBorder in range(1,maxB+1):
      print repr(ixBorder).rjust(8),' |',repr(self.countTerritoriesWithBorders(ixBorder)).rjust(6)


  def printContinentBonusDistributionTable(self):
    print "Distribution of Continent Bonuses"
    print "---------------------------------"
    print "  Bonus |  # of Continents"
    maxBName, maxB = self.getLargestBonusContinent()
    for ixBonus in range(0,maxB+1):
      print repr(ixBonus).rjust(6),' |',repr(self.countContinentsWithBonus(ixBonus)).rjust(6)
          


  def calculateTotalContinentBonus(self):
    total = 0
    for continentElement in self.DOM.getElementsByTagName("continent"):
      total += int(continentElement.getAttribute("bonus"))
    return total

  # todo: check that return value is rounding correctly
  def calculateTotalTerritoryBonus(self):
    territoryCount = len(self.DOM.getElementsByTagName("territory"))
    return territoryCount / int(self.DOM.getElementsByTagName("rules")[0].getAttribute("bonus_per_x_territories"))



  def calculateTotalBoardBonus(self):
    return self.calculateTotalContinentBonus() + self.calculateTotalTerritoryBonus()


  def findContinentFromMembers(self,neighborElementList):
 #   territoryIDSet = set()
#    for territoryElement in neighborElementList:
#      territoryIDSet.append(territoryElement.getAttribute("tid"))
    territoryIDSet = set(neighborElementList)

    for continentElement in self.DOM.getElementsByTagName("continent"):
      if set(continentElement.getAttribute("members")) == territoryIDSet:
        return continentElement
    return None


  def hordify(self, bonus="1", continentNameSuffix="", 
              baseRegex=".*", neighborRegex=".*",verificationMode=False):
    # visit every territory
    territoryElementList = self.DOM.getElementsByTagName("territory")
    for territoryElement in territoryElementList:
      territoryName = territoryElement.getAttribute("name")
      hordesTerritoryName = territoryName + continentNameSuffix
      #print "comparing: ",baseRegex,territoryName
      if (None == re.search(baseRegex,territoryName)):
        #print "no match"
        continue
      # collect the neighbors & self
      neighborElementList = self.findNeighbors(territoryElement, neighborRegex)
      neighborElementList.append(territoryElement)
      if (verificationMode):
        continentElement = self.findContinentFromMembers(neighborElementList)
        if (None != continentElement):
          print "Hordify Continent:",hordesTerritoryName,"found:",continentElement
        else:
          print "Hordify Continent:",hordesTerritoryName,"MISSING!"
      else:  
        # add the continent
        self.addContinent(hordesTerritoryName, neighborElementList, bonus)
      

    

  def printStatistics(self):
    print "Map Name:",self.DOM.getElementsByTagName("board")[0].getAttribute("boardname")
    print "# of Territories:",len(self.DOM.getElementsByTagName("territory"))
    print "# of Continents:",len(self.DOM.getElementsByTagName("continent"))
    print "# of Borders:",len(self.DOM.getElementsByTagName("border"))
    print "Total Continent Bonus",self.calculateTotalContinentBonus()
    print "Total Territory Bonus",self.calculateTotalTerritoryBonus()
    print "Total Bonus",self.calculateTotalBoardBonus()
    print ""
    self.printBorderDistributionTable()
    print ""
    self.printContinentBonusDistributionTable()

  # todo: maybe create knights tour config object

  def deleteAllBorders(self):
    pass

  def deleteAllTerritories(self):
    pass

 
  def getContinentsWithTerritory(self, territoryID):
    continentSet = set()
    for continent in self.DOM.getElementsByTagName("continent"):
      if territoryID in continent.getAttribute("members").split(','):
        continentSet.add(continent)

    return continentSet

class HexGridWGMap(WGMap):
  pass

class SquareGridWGMap(WGMap):
  def createGridTerritories(self, numRows, numCols, xOrigin=10, yOrigin=10, xOffset=20, yOffset=20):
    '''xOrigin,yOrigin is the position of the upper left grid box.  offsets are width of the grid boxes (all ints)'''
    xpos = xOrigin
    for row in range(numRows):
      ypos = yOrigin
      for col in range(numCols):
        territoryName = str(row) + "." + str(col)
        self.addTerritory(territoryName, str(xpos), str(ypos))
        ypos += yOffset
      xpos += xOffset
 
  def gridName(self, row, col):
    return str(row) + "." + str(col)

  def createGridContinentBlocks(self, rows, cols, bonus):
    ''' creates continents of every 2x2 block '''
    for uly in range(rows-1):
      for ulx in range(cols-1):
        territoryElements = []
        # contintent name is name of UL territory
        #print "gridname", self.gridName(uly,ulx)
        territoryElement = self.getTerritoryElementByName( 
            self.gridName(uly,ulx))
        #print "territoryElement",territoryElement
        territoryElements.append( territoryElement)
        territoryElements.append( self.getTerritoryElementByName( 
            self.gridName(uly+1,ulx)))
        territoryElements.append( self.getTerritoryElementByName( 
            self.gridName(uly,ulx+1)))
        territoryElements.append( self.getTerritoryElementByName( 
            self.gridName(uly+1,ulx+1)))
        
        self.addContinentFromElements(self.gridName(uly,ulx),territoryElements, bonus)

  def addGridBorderByOffset(self, fromID,numRows,numCols,toRow,toCol):
    if (toRow >= 0 and toCol >= 0 and toRow < numRows and toCol < numCols):
      newBorderElement = self.DOM.createElement("border")
      toTerritoryName = str(toRow) + "." + str(toCol)
      toID = self.getTerritoryIDFromName(toTerritoryName)
      self.addBorder(fromID, toID)
      

  def connectGridTerritoriesSquareNeighbors(self, numRows, numCols):
    '''Adds borders for a grid created by createGridTerritories.  All arguments are ints. (incomplete)'''

    if (self.DOM.getElementsByTagName("borders") == None):
      newBordersElement = self.DOM.createElement("borders")
      self.DOM.getElemntsByTagName("board")[0].appendChild(newBordersElements)
      
    for row in range(numRows):
      for col in range(numCols):
        newBorderElement = self.DOM.createElement("border")
        # todo: need to calculate name
        #newBorderElement.setAttribute("name",str(name))

        territoryName = str(row) + "." + str(col)
        fromID = self.getTerritoryIDFromName(territoryName)
        if (row > 0):
          toName = str(row-1) + "." + str(col)
          toID = self.getTerritoryIDFromName(toName)
          
          #finish this.



class KnightWGMap(SquareGridWGMap):
  def connectGridTerritoriesKnights(self, numRows, numCols):
    '''
    Adds borders as a knight could attack for a grid created 
    by createGridTerritories.  All arguments are ints.
    '''
    if self.DOM.getElementsByTagName("borders") == None:
      newBordersElement = self.DOM.createElement("borders")
      self.DOM.getElementsByTagName("board")[0].appendChild(newBordersElements)
      

    for row in range(numRows):
      for col in range(numCols):
        # skip half the squares since borders are two way
        if (row+col)%2 == 0:
          continue          
        fromTerritoryName = str(row) + "." + str(col)
        fromID = self.getTerritoryIDFromName(fromTerritoryName)
        self.addGridBorderByOffset(fromID,numRows,numCols,row-2,col-1)
        self.addGridBorderByOffset(fromID,numRows,numCols,row-2,col+1)
        self.addGridBorderByOffset(fromID,numRows,numCols,row-1,col-2)
        self.addGridBorderByOffset(fromID,numRows,numCols,row-1,col+2)
        self.addGridBorderByOffset(fromID,numRows,numCols,row+1,col-2)
        self.addGridBorderByOffset(fromID,numRows,numCols,row+2,col-1)
        self.addGridBorderByOffset(fromID,numRows,numCols,row+1,col+2)
        self.addGridBorderByOffset(fromID,numRows,numCols,row+2,col+1)

  def createKnightTourGame(self, filePath, rows, cols, rowHeight, colWidth,
                           numDeadSquares=0, retryAttempts=5, xOrigin=-1, yOrigin=-1):
    '''
    returns True if a board was created, False if board creation failed.
    '''
    if xOrigin < 0:
      xOrigin = colWidth/2
    if yOrigin < 0:
      yOrigin = rowHeight/2
    
    self.setBoardName("Knight's Tour " + str(rows) + "x" + str(cols))

    self.createGridTerritories(rows, cols, xOrigin, yOrigin, rowHeight, colWidth)   
    self.connectGridTerritoriesKnights(rows, cols)
    self.createGridContinentBlocks(rows,cols,1)

    territoriesToDelete = numDeadSquares
    territoriesDeleted = [] 
    while(territoriesToDelete > 0):
      # todo: Can we sort territories in some way to make good boards more likely?
      # 
      row = random.randint(0, rows-1)
      col = random.randint(0, cols-1)
      # don't use this square if it is one of the two that 
      # attack a corner square
      if ((row == 1 and col == 2) or
          (row == 2 and col == 1) or
          (row == rows-2 and col == cols-3) or
          (row == rows-3 and col == cols-2) or
          (row == 1 and col == cols-3) or
          (row == 2 and cols == cols-2) or
          (row == rows-2 and col == 2) or
          (row == rows-3 and col == 1)):
        continue

      # Also don't use this square if it would create a continent with only
      # one territory in it.
      if self.minContinentSize(self.gridName(row,col)) <= 2:
        continue

      if (self.deleteTerritoryByName(self.gridName(row,col))):
        territoriesToDelete -= 1
        territoriesDeleted.append([row, col])
    
    if (self.checkOneTerritoryCanReachAll() == False):
      if (retryAttempts > 0):
        retryAttempts -= 1
        self.DOM.clear()  
        if (not self.createKnightTourGame(rows, cols, rowHeight, colWidth,
                           numDeadSquares, xOrigin, yOrigin, retryAttempts)):
          return False
      else:
        return False

    self.createKnightTourPNG(filePath, rows, cols, rowHeight, colWidth, 
                             xOrigin, yOrigin, territoriesDeleted)

    self.saveMapToFile(filePath + ".xml")

    return True
 

  def setKnightIcons(self, wkpath, bkpath):
    self.whiteKnightImage = Image.open(wkpath)
    self.blackKnightImage = Image.open(bkpath)
    

  # todo: territoriesDeleted needs to be handled
  #todo: change putpixel to the  faster way
  def createKnightTourPNG(self, filePath, rows, cols, rowHeight, colWidth, 
                          xOrigin, yOrigin, territoriesDeleted):

    im = Image.new("RGB", (rows*rowHeight, cols*colWidth), "white")
    # todo: these should all be rowHeight
    borderSize = 3; #borders are actually twice this. todo:
    for x in range(cols*colWidth):
      for y in range(rows*rowHeight):
        row = floor(y/rowHeight)
        col = floor(x/colWidth)
        #print x,y
        #print im.getpixel((x,y))
        if ((row+col) % 2 == 0): #black square
          if (x - col*colWidth) >=  borderSize and (y - row*rowHeight) >= borderSize and ((col+1)*colWidth - x) >  borderSize and ((row+1)*rowHeight - y) > borderSize:
            im.putpixel((x,y), (1, 1, 1)) #off color centers
          else:
            im.putpixel((x, y), (0, 0, 0)) 
        else: #white square 
          if (x - col*colWidth) >= borderSize and (y - row*rowHeight) >= borderSize and ((col+1)*colWidth - x) >  borderSize and ((row+1)*rowHeight - y) > borderSize:
            im.putpixel((x,y), (245, 254, 254)) #off color centers
          else:
            im.putpixel((x, y), (255, 255, 255)) 


    #paste in the knight icons to the deleted territories
    for territory in territoriesDeleted:
      (delr, delc) = territory
      px = delr*colWidth
      py = delc*rowHeight
      if ((delr+delc) % 2 == 0): #black square
        im.paste(self.whiteKnightImage, (px+borderSize, py+borderSize)) 
      else:
        im.paste(self.blackKnightImage, (px+borderSize, py+borderSize)) 

    im.save(filePath + ".png")


def run():

  wgmap = WGMap()
  ##### Testing - Hordify
  '''
  wgmap.loadMapFromFile('//BHO/data/wargear development/scripts/KnightsTour8x8.xml')
  print "Statistics before Hordify\n"
  wgmap.printStatistics()
  wgmap.hordify(2,"_h",r"new",r"new",True)
  wgmap.hordify(2,"_h",r"new",r"new")
  print "\n\nStatistics after Hordify\n"
  wgmap.hordify(2,"_h",r"new",r"new",True)
  
  wgmap.printStatistics()
  wgmap.saveMapToFile('//BHO/data/wargear development/scripts/SimpleBoardHordes.xml')
  '''
  #### Testing - Knight Tour


  wgmap.loadMapFromFile('//BHO/data/wargear development/scripts/KTCardTest12x12.xml')
  wgmap.setKnightIcons('//BHO/data/wargear development/Knights Tour/WhiteKnightIcon.png',
                       '//BHO/data/wargear development/Knights Tour/BlackKnightIcon.png')

  if (wgmap.createKnightTourGame(
      "//BHO/data/wargear development/Knights Tour/KnightsTour",
      12,12,50,50,36)):
    print "succesfully created a map :^)"
  else:
    print "map creation failed. :^( "



               
