'''
Created on Jan 20, 2011

@author: presto
'''

class WGSeven(object):
    '''
    The board 'Seven' on wargear
    '''


    def __init__(self):
        '''
        Constructor
        '''
        self.rows = 7
        self.cols = 7
        self.board = [[' ' for r in self.rows] for c in self.cols]
        

    def setBoard(self,boardString):
      '''
      boardString - 'wwwwwwwbbbbbbb       ...' 
      'w' - Empty white
      'b' - Empty black
      'W' - White with one
      'B' - Black with one
      '+' - Neutral    
      '''
      
      r = 0
      c = 0 
      for b in boardString:
        self.board[c][r] = b
    
    def printBoardState(self):
      for r in self.rows:
        for c in self.cols:
          print self.board[c][r],
        print
        
      
      
    def canAttack(self,cFrom,rFrom,cTo,rTo):
      '''
      check if this is a valid attack
      '''
      if(self.board[cFrom][rFrom] == 'W'):
        return (self.board[cTo][rTo] == 'b'
                or self.board[cTo][rTo] == '+')
      if(self.board[cFrom][rFrom] == 'B'):
        return (self.board[cTo][rTo] == 'w'
                or self.board[cTo][rTo] == '+')
        
      return False
        
    def makeAttack(self,cFrom,rFrom,cTo,rTo):
      
      '''
      Assumes this is a valid attack 
      '''
      
      self.board[cTo][rTo] = self.board[cFrom][rFrom]
      self.board[cFrom][rFrom] = self.board[cFrom][rFrom].tolower()
        
        
    def isWinner(self):
      wCount = 0
      bCount = 0
      
      for r in self.rows:
        for c in self.cols:
          if(self.board[c][r].tolower() == 'w'):
            wCount = wCount + 1
          if(self.board[c][r].tolower() == 'b'):
            bCount = bCount + 1
            
      if (wCount >= 23):
        return 'w'
      if(bCount >= 23):
        return 'b'
      return '+'
        
    def makeTransfer(self,cFrom,rFrom,cTo,rTo):
       '''
      Assumes this is a valid attack 
      '''
      self.board[cTo][rTo] = self.board[cFrom][rFrom]
      self.board[cFrom][rFrom] = self.board[cFrom][rFrom].tolower()

     
        