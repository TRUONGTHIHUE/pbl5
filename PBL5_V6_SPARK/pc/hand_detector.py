"""MediaPipe palm detector via OpenCV DNN, not part of the barcode YOLO model.
Postprocessing follows OpenCV Zoo's Apache-2.0 MPPalmDet (see THIRD_PARTY_NOTICES).
Only palm visibility is estimated: not who owns a hand or whether it holds an object.
"""
from pathlib import Path

MODEL_NAME='palm_detection_mediapipe_2023feb.onnx'

class PalmDetector:
    def __init__(self, path: Path, confidence=.65):
        import cv2
        import numpy as np
        self.cv2,self.np,self.confidence=cv2,np,confidence
        self.net=cv2.dnn.readNet(str(path))
        # MediaPipe SSD: 24x24 with two anchors, 12x12 with six anchors.
        self.anchors=np.array([((x+.5)/grid,(y+.5)/grid)
            for grid,repeats in ((24,2),(12,6))
            for y in range(grid) for x in range(grid) for _ in range(repeats)],dtype=np.float32)

    def infer(self, image):
        cv,np=self.cv2,self.np
        h,w=image.shape[:2];scale=192/max(h,w)
        rw,rh=int(w*scale),int(h*scale)
        resized=cv.resize(image,(max(1,rw),max(1,rh)))
        left,top=(192-rw)//2,(192-rh)//2
        padded=cv.copyMakeBorder(resized,top,192-rh-top,left,192-rw-left,cv.BORDER_CONSTANT,value=(0,0,0))
        blob=cv.cvtColor(padded,cv.COLOR_BGR2RGB).astype(np.float32)/255
        self.net.setInput(blob[None,...])
        outputs=self.net.forward(self.net.getUnconnectedOutLayersNames())
        regression=next(x for x in outputs if x.shape[-1]==18)[0]
        logits=next(x for x in outputs if x.shape[-1]==1)[0,:,0]
        scores=1/(1+np.exp(-np.clip(logits,-80,80)))
        selected=np.where(scores>=self.confidence)[0]
        if not len(selected):return []
        centres=(regression[selected,:2]/192+self.anchors[selected])*max(w,h)
        wh=regression[selected,2:4]/192*max(w,h)
        offset=np.array([left/scale,top/scale])
        xy1=centres-wh/2-offset;xy2=centres+wh/2-offset
        # NMSBoxes requires x,y,width,height (not x1,y1,x2,y2).
        boxes=np.c_[xy1,xy2-xy1].tolist()
        keep=cv.dnn.NMSBoxes(boxes,scores[selected].tolist(),self.confidence,.3)
        result=[]
        for k in np.asarray(keep).reshape(-1):
            x1,y1=xy1[k];x2,y2=xy2[k]
            x1,y1=max(0,float(x1)),max(0,float(y1))
            x2,y2=min(w,float(x2)),min(h,float(y2))
            if x2>x1 and y2>y1:result.append((x1/w,y1/h,x2/w,y2/h))
        return result
