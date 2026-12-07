# 파이카메라와 OpenCV를 이용한 얼굴 탐지 프로그램
from picamera2 import Picamera2
import cv2

# 1. 모델 로드 (CascadeClassifier) - 정면 얼굴 탐지용 XML 파일 불러오기
cascade_path = '/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml'
face_cascade = cv2.CascadeClassifier(cascade_path)

# 2. 카메라 해상도 설정하고 스트리밍 시작 (Picamera2)
picam2 = Picamera2()
picam2.preview_configuration.main.size = (640, 480)
picam2.preview_configuration.main.format = "RGB888"
picam2.configure("preview")
picam2.start()

# 3. 얼굴 탐지
def detect_face(im):
    # 연산 속도를 높이기 위해 흑백 이미지로 변환
    gray = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    
    # 얼굴 탐지 실행
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(40,40))
    
    for (x, y, w, h) in faces:
        # 얼굴 위치에 초록색 사각형 테두리(두께 2) 그리기
        cv2.rectangle(im, (x, y), (x + w, y + h), (0, 255, 0), 2)
        # 텍스트가 화면 상단 밖으로 잘리지 않도록 위치 보정
        text_y = max(y - 10, 20)
        # 사각형 위에 "Person"이라는 초록색 텍스트 표시
        cv2.putText(im, "Person", (x, text_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    return im


# 4. 실시간 루프를 통해 프레임을 계속 캡처하여 얼굴을 표시
while True:
    im = picam2.capture_array()
    im = detect_face(im)
    cv2.imshow("preview", im)
    
    if cv2.waitKey(1) == ord('q'):
        break

picam2.stop()
cv2.destroyAllWindows()