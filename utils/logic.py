# logic.py - Crowd and bag logic
import cv2
import numpy as np
import time

CROWD_THRESHOLD = 10
DISTANCE_THRESHOLD = 100
ABANDONED_TIME = 30  # seconds

bag_tracks = {}


def process_frame(frame, detections, alert_manager):
    person_boxes = [d['bbox'] for d in detections if d['label'] == 'person']
    bag_boxes = [d['bbox'] for d in detections if d['label'] in ['backpack', 'handbag', 'suitcase']]
    timestamp = time.time()

    # Draw person boxes
    for box in person_boxes:
        cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0,255,0), 2)
    # Draw bag boxes
    for box in bag_boxes:
        cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (255,255,0), 2)

    # Count logic
    person_count = len(person_boxes)
    bag_count = len(bag_boxes)
    alert_text = "System Normal"
    risk_level = "NORMAL"

    # Crowd logic
    crowd_alert = None
    if person_count > CROWD_THRESHOLD:
        alert_text = f"CROWD ALERT: {person_count} people detected"
        risk_level = "CRITICAL"
        crowd_alert = {'type': 'crowd', 'message': alert_text}

    # Abandoned bag logic
    abandoned_alert = None
    for idx, bag in enumerate(bag_boxes):
        bag_center = ((bag[0]+bag[2])//2, (bag[1]+bag[3])//2)
        min_dist = min([np.linalg.norm(np.array(bag_center)-np.array(((p[0]+p[2])//2, (p[1]+p[3])//2))) for p in person_boxes] or [float('inf')])
        bag_id = f'bag_{idx}'
        if min_dist > DISTANCE_THRESHOLD:
            if bag_id not in bag_tracks:
                bag_tracks[bag_id] = {'start': timestamp, 'last': timestamp, 'pos': bag_center}
            else:
                bag_tracks[bag_id]['last'] = timestamp
            if timestamp - bag_tracks[bag_id]['start'] > ABANDONED_TIME:
                alert_text = "ABANDONED BAG ALERT"
                risk_level = "CRITICAL"
                abandoned_alert = {'type': 'abandoned', 'message': alert_text}
                cv2.rectangle(frame, (bag[0], bag[1]), (bag[2], bag[3]), (0,0,255), 3)
        else:
            bag_tracks.pop(bag_id, None)

    # Risk coloring
    if risk_level == "NORMAL" and (person_count > CROWD_THRESHOLD * 0.7 or bag_count > 0):
        risk_level = "WARNING"

    # Alert priority
    alert = alert_manager.get_alert(abandoned_alert, crowd_alert)

    sys_status = {
        'mode': 'LIVE',  # This can be set dynamically if needed
        'person_count': person_count,
        'bag_count': bag_count,
        'alert_text': alert_text,
        'risk_level': risk_level
    }
    return frame, alert, sys_status
