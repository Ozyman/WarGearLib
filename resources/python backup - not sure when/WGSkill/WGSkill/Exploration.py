'''
Created on Aug 28, 2015

@author: presto
'''
import trueskill


def printRatings(ratings):
  for ix,r in enumerate(ratings):
    print "Player {}: {} w/{}".format(ix+1,r.mu,r.sigma)
  print "\n\n"

def ratingAdjust(ratings,ranks):
  oldRatings= []
  #newRatings = []
  for ix in range(nPlayers):
    oldRatings.append([ratings[ix]])
    
  newRatings = ts.rate(oldRatings,ranks=ranks)
  for ix,r in enumerate(newRatings):
    [ratings[ix],] = r
  return ratings 

if __name__ == '__main__':
    MU = 1000
    SIGMA = MU / 3
    BETA = SIGMA / 2
    TAU = SIGMA / 100
    ts = trueskill.TrueSkill(mu=MU,sigma=SIGMA,beta=BETA,tau=TAU)

    nPlayers = 5
    ratings = [0 for x in range(nPlayers)]
    for playerIx in range(nPlayers):
      ratings[playerIx] = ts.create_rating()
     

    ranks =  [0,1,1,1,1]
    ratings = ratingAdjust(ratings,ranks)  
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
    r1 = ts.create_rating()
    r2 = ts.create_rating()
    r3 = ts.create_rating()
    r4 = ts.create_rating()
    print "INITIAL SETUP:"
    printRatings([r1,r2,r3,r4])
    ([r1,],[r2,],[r3,],[r4,]) = ts.rate([[r1],[r2],[r3],[r4]],ranks=[0,1,1,1])
    print "P1 Wins"
    printRatings([r1,r2,r3,r4])
    ([r1,],[r2,],[r3,],[r4,]) = ts.rate([[r1],[r2],[r3],[r4]],ranks=[0,1,1,1])
    print "P1 Wins"
    printRatings([r1,r2,r3,r4])
    ([r1,],[r2,],[r3,],[r4,]) = ts.rate([[r1],[r2],[r3],[r4]],ranks=[0,1,1,1])
    print "P1 Wins"
    printRatings([r1,r2,r3,r4])
    ([r1,],[r2,],[r3,],[r4,]) = ts.rate([[r1],[r2],[r3],[r4]],ranks=[0,1,1,1])
    print "P1 Wins"
    printRatings([r1,r2,r3,r4])

    ([r2,],[r1,],[r3,],[r4,]) = ts.rate([[r2],[r1],[r3],[r4]],ranks=[0,1,1,1])
    print "P2 Wins"
    printRatings([r1,r2,r3,r4])

    ([r2,],[r1,],[r3,],[r4,]) = ts.rate([[r2],[r1],[r3],[r4]],ranks=[0,1,1,1])
    print "P2 Wins"
    printRatings([r1,r2,r3,r4])
    
    ([r2,],[r1,],[r3,],[r4,]) = ts.rate([[r2],[r1],[r3],[r4]],ranks=[0,1,1,1])
    print "P2 Wins"
    printRatings([r1,r2,r3,r4])
    """