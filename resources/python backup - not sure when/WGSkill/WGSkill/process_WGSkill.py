#! /usr/bin/python

import cgi, os
import cgitb; cgitb.enable()
#import urllib
#import Exploration
#from cStringIO import StringIO
import sys
#import csv
import WGSkill
import trueskill
debug = True  #this value is ignored
debugString = ""
# redirect stdout because WGLib library prints a lot of debug info
#old_stdout = sys.stdout
#mystdout = StringIO()

MU = 1000
SIGMA = MU / 3
BETA = SIGMA / 2
TAU = SIGMA / 100

def printRatings(ratings):
  for ix,r in enumerate(ratings):
    print "Player " +str(ix+1) + ": " + str(r.mu) +" w/ "+ str(r.sigma)
  print "\n\n"

def printRatings2String(ratings,winner):
  s = ""
  for ix,r in enumerate(ratings):
    if ix == winner:
      s+= "<td style=\"font-weight:bold\">"
    else:
      s+= "<td>"
    s +=  "Player " +str(ix+1) + ": " + str(int(r.mu)) +" w/ "+ str(int(r.sigma)) + "</td>"
  s += "\n\n"
  return s

def ratingAdjust(ts,ratings,ranks):
  oldRatings= []
  #newRatings = []
  for r in ratings:
    oldRatings.append([r])
    
  newRatings = ts.rate(oldRatings,ranks=ranks)
  for ix,r in enumerate(newRatings):
    [ratings[ix],] = r
  return ratings 



def applyWGSkill(form):
  
  
  MU = float(form["mu"].value)
  SIGMA = float(form["sigma"].value)
  BETA = float(form["beta"].value)
  TAU = float(form["tau"].value)
    
  #outHTML = "NUMGAMES: " +  form["numGames"].value
  #outHTML += "<br />NUMPLAYERS: " + form["numPlayers"].value
  nGames = int(form["numGames"].value)
  nPlayers = int(form["numPlayers"].value)
  debug = False
  if "debug" in form:
    debug = True

  """
  outHTML = ""
  for key in form:
     outHTML += str(key) + ": " + str(form[key]) + "<br />"

  """  
  
  ts = trueskill.TrueSkill(mu=MU,sigma=SIGMA,beta=BETA,tau=TAU)
  
  ratings = [0 for x in range(nPlayers)]
  for playerIx in range(nPlayers):
    ratings[playerIx] = ts.create_rating()

    
  outHTML = "<table border=1>"

  for gameIx in range(nGames):
    outHTML += "<tr><td>Game "+str(gameIx+1) + "</td>"
    numPlayers = 0  
    gRatings = []
    gRanks = []
    gRIx = []
    gameWinner = -1
    for playerIx in range(nPlayers):      
      checkBoxName = "round-" + str(gameIx)+ "-"+str(playerIx)
      radioName =  "winner-"+str(gameIx)
      #checkBoxValue = ""
      radioValue = ""
      if checkBoxName in form:
        #checkBoxValue = form[checkBoxName].value
        numPlayers += 1
        gRatings.append(ratings[playerIx])
        gRIx.append(playerIx)
        if radioName in form:
          radioValue = form[radioName].value
          if int(radioValue) == int(playerIx):
            gameWinner = playerIx
            gRanks.append(0)
          else:
            gRanks.append(1)
      #outHTML += "<td>"+checkBoxValue + " " + radioValue + "</td>"      
      
      #outHTML += "<td>c: " + checkBoxValue + " r: " + radioValue + " RANKS:"+ str(gRanks) + " Ratings: " + str(gRatings)      
      #outHTML += "</td>"
    if debug:
      outHTML += "<td>ratings array</td>"
    if len(gRatings) != 0 and len(gRanks) != 0:
      gRatings = ratingAdjust(ts,gRatings, gRanks)
    for pix,r in zip(gRIx,gRatings):
      ratings[pix] = r
    #outHTML += "<td>"
    outHTML += printRatings2String(ratings,gameWinner)
    if debug:
      outHTML += str(gRanks)
    outHTML += "</tr>"
  #outHTML += "<td></td>" + printRatings2String(ratings)
  outHTML += "</table>"
  
  """
  ranks =  [0,1,1,1,1]
  ratings = ratingAdjust(ts,ratings,ranks)  
  printRatings(ratings)
  
  ranks =  [0,1,1,1,1]
  ratings = ratingAdjust(ratings,ranks)  
  printRatings(ratings)
    
  ranks =  [0,1,1,1,1]
  ratings = ratingAdjust(ratings,ranks)  
  printRatings(ratings)

  ranks =  [1,0,1,1,1]
  ratings = ratingAdjust(ratings,ranks)  
  printRatings(ratings)

  ranks =  [1,0,1,1,1]
  ratings = ratingAdjust(ratings,ranks)  
  printRatings(ratings)
  """
  return outHTML
  #return "testing"



#####################
# MAIN STARTS HERE
#####################


form = cgi.FieldStorage()



# Get filename here.
#fileitem = form['filename']

print "Content-type: text/html\n"
print "<html><body>"
print applyWGSkill(form)
#print "testtting"
print "</body></html>"




#   
#print """\
##Content-Type: text/html\n
#<html>
#<body>
#   <p>%s</p>
#</body>
#</html>
#""" % (message,)