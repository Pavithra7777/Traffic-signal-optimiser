from flask import Flask, render_template, Response, jsonify
import cv2
import time

from detector import VehicleDetector
from signal_controller import TrafficSignalController

app = Flask(__name__)

detector = VehicleDetector()
controller = TrafficSignalController()

cap = cv2.VideoCapture(0)   # CAMERA ACCESS
controller.start()

last_second = time.time()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/video")
def video():
    def generate():
        global last_second

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            detections = detector.detect(frame)

            h, w, _ = frame.shape
            lane_width = w // 4
            lane_counts = [0, 0, 0, 0]

            for x, y, bw, bh, label in detections:
                lane = min(x // lane_width, 3)
                lane_counts[lane] += 1

                cv2.rectangle(frame, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
                cv2.putText(frame, label, (x, y - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            # update future green times ONLY
            controller.calculate_green_times(lane_counts)

            # update signal once per second
            if time.time() - last_second >= 1:
                controller.update()
                last_second = time.time()

            _, buffer = cv2.imencode(".jpg", frame)
            yield (b"--frame\r\n"
                   b"Content-Type: image/jpeg\r\n\r\n" +
                   buffer.tobytes() + b"\r\n")

    return Response(generate(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/status")
def status():
    return jsonify({
        "lane": controller.current_lane + 1,
        "signal": controller.signal,
        "timer": controller.timer,
        "green_times": controller.green_times
    })

if __name__ == "__main__":
    app.run(debug=True)
