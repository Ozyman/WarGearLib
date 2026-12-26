from xml.dom.minidom import parse

class WGTerritory:
  """Storage of and access to a WarGear territory"""
  def __init__(self):
    self.name = ""

class WGBoard:
  """Storage of and access to a WarGear territory"""
  def __init__(self):
    self.boardid = ""
    self.boardname = ""
    self.version_major = ""
    self.version_minor = ""
    self.min_players = ""
    self.max_players = ""
    self.available_players ="2,3,4,5,7,8,9,10,12,13,14,15,16"
    self.designer="" 
    self.description=""
    self.blocked_colors="0" 
    self.price="0" 
    self.boardstatus="Dev" 
    self.rating_average="0"  
    self.rating_bayesian="0"  
    self.num_ratings="0"  
    self.favorites="0"  
    self.image_extension="png"  
    self.image_version="1"  
    self.fill_extension="0"  
    self.fog_extension="0"  
    self.fill_mode="Fill Mode"  
    self.layers="Single Layer"  
    self.fog_image="Default"  
    self.gameplay_type="Turn Based"  
    self.createstamp=""  
    self.submitstamp="0"  
    self.betastamp="0"  
    self.livestamp="0"  
    self.gamecount="0"  
    self.panel_x="0"  
    self.panel_y="0"  
    self.panel_width="0"  
    self.panel_height="0"  
    self.promoter="0"  
    self.player_border="On"  
    self.player_bgtransparency="Transparent"  
    self.player_bgcolor="0"  
    self.flags="0"  
    self.last_host="0"  
    self.imageversion="0"  
    self.cardversion="0"  
    self.attack_border_display="Arrows"  
    self.fortify_border_display="Arrows"  
    self.panel_enable="1"
    self.territories = {}

class WGMap:
  """Storage of and access to a WarGear map"""

  def __init__(self):
    self.board = WGBoard();

    

  def loadBoardFromXML(self, xmlBoard):
    """Loads the board elements from the XML"""
    self.boardid = xmlBoard[0].getAttribute("boardid")
    self.boardname = xmlBoard[0].getAttribute("boardname")
   
  # Given XML create a WGMap object from it.
  def loadMapFromXML(self, xmlMap):
    """Fills in the WGMap state from XML"""
    tagWarGearXML = xmlMap.getElementsByTagName("WarGearXML")
    self.loadBoardFromXML(tagWarGearXML[0].getElementsByTagName("board"))
    self.loadTerritoriesFromXML(tagWarGearXML[0].getElementsByTagName("territories"))

  def loadMapFromFile(self, filePath):
    """Fills in the WGMap state from a file"""
    fileHandle = open(filePath)    
    mapXML = parse(fileHandle)
    self.loadMapFromXML(mapXML)

  

  def generateXML(self):
    """
# Create the minidom document
doc = Document()

# Create the <wml> base element
wml = doc.createElement("wml")
doc.appendChild(wml)

# Create the main <card> element
maincard = doc.createElement("card")
maincard.setAttribute("id", "main")
wml.appendChild(maincard)

# Create a <p> element
paragraph1 = doc.createElement("p")
maincard.appendChild(paragraph1)

# Give the <p> elemenet some text
ptext = doc.createTextNode("This is a test!")
paragraph1.appendChild(ptext)

# Print our newly created XML
print doc.toprettyxml(indent="  ")

(This code was highlighted by Gnu source-highlight.  You can grab a text version here.)  Here's what the above code produces:

<?xml version="1.0" ?>
<wml>
  <card id="main">
    <p>
      This is a test!
    </p>
  </card>
</wml>
    """
    doc = Document()
    WGXElement = doc.createElement("WarGearXML")
    doc.appendChild(WGXElement)
    doc.appendChild(board.generateXML())

    return doc


  def writeBoardToXMLFile(self,filePath):
    mapXML = self.generateXML()
    fileHandle = open(filePath)
    fileHandle.write(mapXML)
    fileHandle.close()

  
  def loadTerritoriesFromXML(self, xmlTerritories):
    """Loads the map elements from XML"""    
    pass

  def printMap(self):
    """Prints the state of the object to stdout"""
    print "boardid =",self.boardid
    print "boardname =",self.boardname

    


  

                     
    
