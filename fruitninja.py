import cv2
import mediapipe as mp
import time
from hand_tracking import HandTracking as ht
import pygame as pg
import random as rand

#intialize window height/width
SCREEN_WIDTH = 1.2 * 960
SCREEN_HEIGHT = 1.2 * 540

#initialize webcam
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1.5 * SCREEN_HEIGHT)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1.5 * SCREEN_WIDTH)

detector = ht.handDetector(detect=8)

class game():
    def __init__(self,scene):
        self.running = True
        self.lose = False

        self.scene = scene
        self.positions = [[-1,-1]]
        self.trail_length = 6
        self.splatter_amt = 500
        
        #initalize fps
        self.pTime = 0
        self.cTime = 0

        self.fruits = []
        self.slice = 0

        self.splatter = []

        self.score = 0

        self.cursor_chill = pg.image.load("assets/cursor0.png")
        self.cursor_antichill = pg.image.load("assets/cursor1.png")
        self.anti_chill_check = False
        self.cursor = self.cursor_chill 
        self.orientation = -1

        self.og_time = time.time()
        self.curr_time = 0

    def display(self):
        self.scene.fill((0,0,0))
        self.scene.blit(bg,(0,0))
        for fruit in self.splatter:
            img = pg.image.load(f"assets/{fruit[0]}_stain.png")
            self.scene.blit(img,(fruit[1],fruit[2]))


    def display_fps(self):
        self.cTime = time.time()
        fps = 1/(self.cTime - self.pTime)
        self.pTime = self.cTime
        self.curr_time = (self.cTime - self.og_time)
        fps = int(fps)
        font = pg.font.SysFont(None, 30)
        fps_text = font.render(f'FPS: {fps}', True, (255, 255, 255))
        self.scene.blit(fps_text, (10, 10))
        score= font.render(f'Score: {self.score} ({self.score/self.curr_time:.3f})', True, (255, 255, 255))
        self.scene.blit(score, (10, 30))
        timer = font.render(f'Timer: {int(self.curr_time//60)}:{int(self.curr_time%60):02d}', True, (255, 255, 255))
        self.scene.blit(timer, (10, 50))

    def addFruit(self):
        fruits = ["banana", "blueberry", "grape", "kiwi", "mango", "orange", "pomegranate", "watermelon", "bomb"]
        idx = rand.randint(0,8)
        self.fruits.append(fruit(fruits[idx],self,self.scene,SCREEN_WIDTH,SCREEN_HEIGHT,2))


def handTrack(img):
    #handtracking module
    img = cv2.flip(img,1)
    img = detector.findHands(img,False)
    lmList = detector.findPosition(img)
    if len(lmList) != 0:
        #show index finger
        cv2.circle(img, (lmList[detector.detect][1],lmList[detector.detect][2]), 10, (255,0,0), cv2.FILLED)
    if len(lmList) != 0:
        return img, lmList[detector.detect][1], lmList[detector.detect][2]
    return img, -10, -10

class fruit():
    def __init__(self,name,game,scene,S_w, S_h,v):
        self.name = name
        self.game = game
        self.scene = scene
        self.idx = len(self.game.fruits)
        self.S_w = S_w
        self.S_h = S_h
        self.positionX = rand.random() * 0.7 * S_w + 0.15 * S_w
        self.positionY = rand.random() * S_h * 0.5
        self.velX = rand.random() * 2*v - v
        self.velY = rand.random() * 2*v - v
        self.img = pg.image.load(f"assets/{name}.png")
        self.tol = 20
        self.anti_chill_check = False
        self.frames = [[self.positionX,self.positionY]]
        self.frames_trail = 30

    def display(self):
        for i in range(len(self.frames)):
            self.img.set_alpha(255 / (1.5 ** i))
            self.scene.blit(self.img, (self.frames[i][0],self.frames[i][1]))
        

    def check_slice(self):
        if((self.game.positions[-1][0] - self.tol < self.positionX and self.positionX < self.game.positions[-1][0] + self.tol) and (self.game.positions[-1][1] - self.tol < self.positionY and self.positionY < self.game.positions[-1][1] + self.tol)):
            if self.name == "bomb":
                self.game.running = False
                self.game.lose = True
            else:
                i = self.idx + 1
                while i < len(self.game.fruits):
                    self.game.fruits[i].idx -= 1
                    i += 1
                self.game.fruits.pop(self.idx)
                self.game.score += 1
                self.game.splatter.append([self.name,self.positionX,self.positionY])

                if(len(self.game.splatter) > self.game.splatter_amt):
                    self.game.splatter.pop(0)

        if((self.game.positions[-1][0] - 2 * self.tol < self.positionX and self.positionX < self.game.positions[-1][0] + 2 * self.tol) and (self.game.positions[-1][1] - 2 * self.tol < self.positionY and self.positionY < self.game.positions[-1][1] + 2 * self.tol)):
            self.anti_chill_check = True
        else:
            self.anti_chill_check = False
        

        if(self.positionX < 0 or self.positionX > SCREEN_WIDTH or self.positionY < 0 or self.positionY > SCREEN_HEIGHT):
            i = self.idx + 1
            while i < len(self.game.fruits):
                self.game.fruits[i].idx -= 1
                i += 1
            self.game.fruits.pop(self.idx)
    
    def move(self):
        self.positionX += self.velX
        self.positionY += self.velY
        self.frames = [[self.positionX, self.positionY]] + self.frames
        if len(self.frames) > self.frames_trail:
            self.frames.pop()


#start pygame
pg.init()
display = pg.display
scene = display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
display.set_caption("Mayank's Fruit Ninja")

bg = pg.image.load("assets/bg.png")
lose = pg.image.load("assets/game_over.png")
gg = pg.image.load("assets/gg.png")
scene.blit(bg,(0,0))

run = True
success, img = cap.read()
img,cursorX,cursorY = handTrack(img)

Game = game(scene)

while Game.running:

    #load screen
    Game.display()

    if Game.curr_time > 600:
        Game.running = False


    #start webcam
    success, img = cap.read()
    img,cursorX,cursorY = handTrack(img)

    #add positions
    if cursorX > 0:
        Game.positions.append([cursorX,cursorY])
        if len(Game.positions) > Game.trail_length:
            Game.positions.pop(0)
    
    #display webcam
    cv2.imshow("WebCam",img)

    temp_anti_chill_check = False
   #checks fruits
    for Fruit in Game.fruits:
        Fruit.display()
        Fruit.check_slice()
        Fruit.move()
        if Fruit.anti_chill_check:
            temp_anti_chill_check = True
    if temp_anti_chill_check:
        Game.anti_chill_check = True
    else:
        Game.anti_chill_check = False
    
    #check cursor mode
    if Game.anti_chill_check:
        Game.cursor = Game.cursor_antichill
        if Game.orientation == 1:
            Game.cursor = pg.transform.flip(Game.cursor,True,False)
    else:
        Game.cursor = Game.cursor_chill
        if Game.orientation == 1:
            Game.cursor = pg.transform.flip(Game.cursor,True,False)



    #flip cursor
    if(len(Game.positions) > 1 and ((Game.positions[-1][0] > Game.positions[-2][0] and Game.orientation == -1) or ((Game.positions[-1][0] < Game.positions[-2][0]) and Game.orientation == 1))):
        if(((Game.positions[-1][0] - (Game.positions[-2][0])) ** 2 + ((Game.positions[-1][1] - (Game.positions[-2][1]))** 2)) > 50):
            Game.orientation  *= -1
            Game.cursor = pg.transform.flip(Game.cursor,True,False)


    #display cursor
    for i in range(len(Game.positions)):
        Game.cursor.set_alpha(255 / 1.5 ** i)
        scene.blit(Game.cursor,(Game.positions[len(Game.positions) - 1 - i][0], Game.positions[len(Game.positions) - 1 - i][1]))

    #display fps
    Game.display_fps()

    if rand.randint(1,25) == 7:
        Game.addFruit()


    #pygame events
    for event in pg.event.get(): 
        #exit command
        if event.type == pg.QUIT: 
            Game.running = False
              
    #update game display        
    display.update()
    

cv2.destroyAllWindows()


while run:
    for event in pg.event.get(): 
        #exit command
        if event.type == pg.QUIT: 
            run = False

    if Game.lose:
        scene.blit(lose,(0,0))
        font = pg.font.SysFont(None, 30)
        text = font.render(f'Oof', True, (255, 255, 255))
        scene.blit(text, (0,0))
        score= font.render(f'Score: {Game.score} ({Game.score/Game.curr_time:.3f})', True, (255, 255, 255))
        scene.blit(score, (0, 20))
        timer = font.render(f'Survived for {int(Game.curr_time//60)} minutes {int(Game.curr_time%60)} seconds !!', True, (255, 255, 255))
        scene.blit(timer, (0, 40))
        display.update()
    else:
        scene.blit(gg,(0,0))
        font = pg.font.SysFont(None, 30)
        text = font.render(f'Congrats!', True, (255, 255, 255))
        scene.blit(text, (0,0))
        score= font.render(f'Score: {Game.score} ({Game.score/Game.curr_time:.3f})', True, (255, 255, 255))
        scene.blit(score, (0, 20))
        display.update()


pg.quit()
