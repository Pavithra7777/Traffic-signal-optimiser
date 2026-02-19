import cv2
import numpy as np

class VehicleDetector:
    def __init__(self):
        self.net = cv2.dnn.readNet("yolov3.weights", "yolov3.cfg")

        with open("coco.names") as f:
            self.classes = f.read().splitlines()

        self.vehicle_classes = ["car", "bus", "truck", "motorbike"]

        layer_names = self.net.getLayerNames()
        self.output_layers = [layer_names[i - 1] for i in self.net.getUnconnectedOutLayers()]

    def detect(self, frame):
        h, w, _ = frame.shape
        blob = cv2.dnn.blobFromImage(frame, 1/255, (416, 416), swapRB=True)
        self.net.setInput(blob)
        outputs = self.net.forward(self.output_layers)

        detections = []

        for output in outputs:
            for det in output:
                scores = det[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]

                if confidence > 0.5 and self.classes[class_id] in self.vehicle_classes:
                    cx, cy, bw, bh = (det[:4] * [w, h, w, h]).astype(int)
                    x = int(cx - bw / 2)
                    y = int(cy - bh / 2)
                    detections.append((x, y, bw, bh, self.classes[class_id]))

        return detections
