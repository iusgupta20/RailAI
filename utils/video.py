# video.py - Video source handling
import cv2
import os

class VideoSource:
    def __init__(self):
        self.source = 0
        self.cap = None
        self.is_file = False
        self.is_external = False
        self.set_camera(0)

    def set_camera(self, cam_index):
        try:
            if self.cap: self.cap.release()
        except Exception: pass
        self.source = int(cam_index)
        self.cap = cv2.VideoCapture(self.source)
        self.is_file = False
        self.is_external = False

    def set_external(self, url):
        try:
            if self.cap: self.cap.release()
        except Exception: pass
        self.source = url
        self.cap = cv2.VideoCapture(self.source)
        self.is_file = False
        self.is_external = True

    def set_source(self, path):
        try:
            if self.cap: self.cap.release()
        except Exception: pass
        self.source = path
        self.cap = cv2.VideoCapture(self.source)
        self.is_file = True
        self.is_external = False

    def get_frame(self, detector):
        if not self.cap or not self.cap.isOpened():
            return None, []
        ret, frame = self.cap.read()
        if not ret or frame is None:
            return None, []
        detections = detector.detect(frame)
        return frame, detections

    def restart_if_needed(self):
        try:
            if self.cap: self.cap.release()
        except Exception: pass
        if self.is_file or self.is_external:
            self.cap = cv2.VideoCapture(self.source)

    def release(self):
        try:
            if self.cap: self.cap.release()
        except Exception: pass
