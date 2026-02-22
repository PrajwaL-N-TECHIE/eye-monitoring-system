from flask import Flask, render_template, Response, jsonify, send_file
from camera import VideoCamera
from fpdf import FPDF
from datetime import datetime
import os

app = Flask(__name__)
video_camera = VideoCamera()

def gen(camera):
    while True:
        frame = camera.get_frame()
        if frame:
            yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen(video_camera), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/toggle_scan/<action>')
def toggle_scan(action):
    if action == 'start':
        video_camera.start_scan()
    else:
        video_camera.stop_scan()
    return jsonify({"status": "ok"})

@app.route('/get_diagnosis')
def get_diagnosis():
    return jsonify({
        "condition": video_camera.prediction,
        "confidence": f"{video_camera.confidence:.1f}%",
        "diagnosis": video_camera.diagnosis,
        "solution": video_camera.solution
    })

# PDF Generation Logic
class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'AI Ocular Diagnostics Report', 0, 1, 'C')
        self.ln(10)

@app.route('/download_report')
def download_report():
    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Header Info
    pdf.cell(0, 10, f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True)
    pdf.ln(5)
    
    # Result Box
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Scan Results", 0, 1)
    pdf.set_font("Arial", size=12)
    
    pdf.cell(50, 10, "Detected Class:", 1)
    pdf.cell(0, 10, f"{video_camera.prediction}", 1, 1, 'L', 1)
    
    pdf.cell(50, 10, "AI Confidence:", 1)
    pdf.cell(0, 10, f"{video_camera.confidence:.1f}%", 1, 1, 'L', 1)
    
    # Diagnosis & Solution
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Medical Assessment", 0, 1)
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Diagnosis:", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, video_camera.diagnosis)
    
    pdf.ln(5)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Recommended Action:", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, video_camera.solution)
    
    filename = "Eye_Health_Report.pdf"
    pdf.output(filename)
    return send_file(filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)