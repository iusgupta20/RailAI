# detection.py - YOLOv8 loading and inference
from ultralytics import YOLO
import cv2

class YoloDetector:
    def __init__(self):
        self.model = YOLO('models/yolov8.pt')
        self.target_classes = ['person', 'backpack', 'handbag', 'suitcase']
        self.class_map = {0: 'person', 24: 'backpack', 26: 'handbag', 28: 'suitcase'}

    def detect(self, frame):
        results = self.model(frame)
        detections = []
        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])
                if cls in self.class_map:
                    label = self.class_map[cls]
                    conf = float(box.conf[0])
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    detections.append({
                        'label': label,
                        'conf': conf,
                        'bbox': (x1, y1, x2, y2)
                    })
        return detections
