# Railway Surveillance System - Flask App
# Main entry point for the AI-based railway surveillance system
# Uses OpenCV, YOLOv8, and Flask for video analysis and dashboard

from flask import Flask, render_template, Response, request, redirect, url_for, jsonify
from utils.video import VideoSource
from utils.detection import YoloDetector
from utils.logic import process_frame
from utils.alerts import AlertManager
import os

app = Flask(__name__)


# Global system status for dashboard
system_status = {
    'mode': 'LIVE',
    'person_count': 0,
    'bag_count': 0,
    'alert_text': 'System Normal',
    'risk_level': 'NORMAL'
}

# Video source manager
video_source = VideoSource()

def generate_frames():
    detector = YoloDetector()
    alert_manager = AlertManager()
    import cv2
    global system_status
    while True:
        frame, detections = video_source.get_frame(detector)
        if frame is None:
            video_source.restart_if_needed()
            continue
        processed_frame, alert, sysdata = process_frame(frame, detections, alert_manager)
        system_status.update(sysdata)
        ret, buffer = cv2.imencode('.jpg', processed_frame)
        if not ret:
            continue
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html', status=system_status)
@app.route('/status')
def status_api():
    return jsonify(system_status)

from flask import request
@app.route('/video_feed')
def video_feed():
    cam = request.args.get('cam')
    url = request.args.get('url')
    # Switch camera or external source if requested
    if cam is not None:
        try:
            video_source.set_camera(cam)
        except Exception as e:
            return f"Camera error: {e}", 500
    elif url:
        try:
            video_source.set_external(url)
        except Exception as e:
            return f"External stream error: {e}", 500
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/upload', methods=['POST'])
def upload():
    global system_status
    if 'video' not in request.files:
        return redirect(url_for('index'))
    file = request.files['video']
    if file.filename == '' or not file.filename.lower().endswith('.mp4'):
        return redirect(url_for('index'))
    upload_path = os.path.join('videos', 'uploads', file.filename)
    file.save(upload_path)
    video_source.set_source(upload_path)
    system_status['mode'] = 'VIDEO'
    # Redirect with query param to trigger video analysis in UI
    return redirect(url_for('index', video_uploaded='1'))

if __name__ == '__main__':
    import cv2
    app.run(host='0.0.0.0', port=5000, debug=False)
