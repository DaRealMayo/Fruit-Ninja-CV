import cv2
import mediapipe as mp
import time

class handDetector():
    def __init__(self, mode=False, maxHands=10, detectionCon=0.5,trackCon=0.5,detect=8):
        self.mode = mode
        self.maxHands = maxHands
        self.detectionCon = detectionCon
        self.trackCon = trackCon
        self.detect = detect

        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(static_image_mode=self.mode,max_num_hands=self.maxHands,min_detection_confidence=self.detectionCon,min_tracking_confidence=self.trackCon)
        self.mpDraw = mp.solutions.drawing_utils

    def findHands(self,img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)
    
        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                if draw:
                    self.mpDraw.draw_landmarks(img, handLms,self.mpHands.HAND_CONNECTIONS)

        return img
    
    def findPosition(self, img, handNo=0, draw=True):

        lmList = []

        if self.results.multi_hand_landmarks:
            for myHand in self.results.multi_hand_landmarks:
                for id, lm in enumerate(myHand.landmark):
                    h, w, c = img.shape
                    #print(lm)
                    cx, cy = int(lm.x*w), int(lm.y*h)
                    if draw:
                        lmList.append([id,cx,cy])
            avgX = []
            avgY = []
            for i in range(len(lmList)):
                 avgX.append(lmList[i][1])
                 avgY.append(lmList[i][2])
            if len(lmList) != 0:
                lmList.append([-1,int(sum(avgX)/len(avgX)),int(sum(avgY)/len(avgY))])
        

        return lmList


def main():
        pTime = 0
        cTime = 0
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT,720)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,1280)
        detector = handDetector()

        while True:
            success, img = cap.read()
            img = cv2.flip(img,1)
            img = detector.findHands(img,False)
            lmList = detector.findPosition(img)
            if len(lmList) != 0:
                #print(img.shape)
                for i in range(len(lmList)):
                    cv2.circle(img, (lmList[i][1],lmList[i][2]), 10, (255,0,0), cv2.FILLED)


            cTime = time.time()
            fps = 1/(cTime - pTime)
            pTime = cTime
            #cv2.putText(img,str(int(fps)),(10,70),cv2.FONT_HERSHEY_PLAIN,3,(255,0,255),5)
            
            cv2.imshow("Image",img)
            if cv2.waitKey(1) == ord('q'):
                 break
        
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
