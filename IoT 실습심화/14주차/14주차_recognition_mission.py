################################################
# 시크릿 모델이 추가되어 있습니다.
# Mission: Mission Clear! 출력되면 성공
################################################
from flask import Flask, Response, jsonify
from picamera2 import Picamera2
import cv2
import time
import os

app = Flask(__name__)

SAVE_DIR = os.path.join('static', 'image')
os.makedirs(SAVE_DIR, exist_ok=True)

# 1. 얼굴 인식 모델
cascade_path = '/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml'
face_cascade = cv2.CascadeClassifier(cascade_path)

# 2. secret 모델
_codes = [47, 117, 115, 114, 47, 115, 104, 97, 114, 101, 47, 111, 112, 101, 110, 99, 118, 52, 47, 104, 97, 97, 114, 99, 97, 115, 99, 97, 100, 101, 115, 47, 104, 97, 97, 114, 99, 97, 115, 99, 97, 100, 101, 95, 115, 109, 105, 108, 101, 46, 120, 109, 108]
secret_path = "".join(chr(c) for c in _codes)
secret_cascade = cv2.CascadeClassifier(secret_path)

picam2 = Picamera2()
picam2.preview_configuration.main.size = (640, 480)
picam2.preview_configuration.main.format = "RGB888"
picam2.configure("preview")
picam2.start()

# 이미지, 얼굴 수, 미션 성공 여부를 함께 반환하도록 수정
def check_mission(im):
    gray = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(60, 60))
    
    mission_clear = False  # 미션 성공 여부 초기화
    
    for (x, y, w, h) in faces:
        # 인식 시 파란색 사각형 표시
        cv2.rectangle(im, (x, y), (x + w, y + h), (255, 0, 0), 2)
        
        # 관심 영역 설정
        roi_gray = gray[y + int(h/2) : y + h, x : x + w]
        
        if roi_gray.size == 0 or roi_gray.shape[0] < 25 or roi_gray.shape[1] < 25:
            continue
            
        detected = secret_cascade.detectMultiScale(
            roi_gray, 
            scaleFactor=1.4,   # 1.3에서 1.4로 약간 상향
            minNeighbors=23,   # 15에서 23으로 상향 (20~26 사이에서 미세 조정)
            minSize=(25, 25)
        )
        
        if len(detected) > 0:
            mission_clear = True  # 미션 성공 상태로 변경
            cv2.rectangle(im, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(im, "Mission Clear!", (x, max(y - 10, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
    return im, len(faces), mission_clear

def generate_frames():
    while True:
        im = picam2.capture_array()
        # 스트리밍에서는 가공된 이미지(im)만 사용
        im, _, _ = check_mission(im)

        ret, buffer = cv2.imencode('.jpg', im)
        if not ret:
            continue
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/stream')
def stream():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/picture', methods=['GET'])
def take_picture():
    im = picam2.capture_array()
    # 이미지와 함께 인식된 얼굴 수, 미션 성공 여부를 받아옴
    im, face_count, is_cleared = check_mission(im)
    
    filename = time.strftime("capture_%Y%m%d_%H%M%S.jpg")
    filepath = os.path.join(SAVE_DIR, filename)
    cv2.imwrite(filepath, im)
    
    # JSON 응답에 인식 결과 데이터를 함께 담아 출력
    return jsonify({
        "image_url": f"/static/image/{filename}",
        "detected_faces": face_count,
        "mission_clear": is_cleared,
        "message": "Mission Clear! 축하합니다!" if is_cleared else "조건을 만족하지 못했습니다. 다시 시도해 보세요."
    })

if __name__ == '__main__':
    try:
        print("비밀 미션 웹 CCTV 서버가 시작되었습니다. (종료: Ctrl+C)")
        app.run(host='0.0.0.0', port=5004, threaded=True)
    finally:
        picam2.stop()
        picam2.close()