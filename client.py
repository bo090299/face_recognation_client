import cv2
import numpy as np
import requests
import pyrealsense2 as rs
import open3d as o3d
import io

# ===== Настройки сервера =====
SERVER_URL = "http://127.0.0.1:8000/api/upload_face/"

# ===== Настройка камеры RealSense =====
pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)

pipeline.start(config)
print("🎥 Камера запущена. Нажми 'q' для выхода.")

try:
    while True:
        # Получаем кадры
        frames = pipeline.wait_for_frames()
        color_frame = frames.get_color_frame()
        depth_frame = frames.get_depth_frame()

        if not color_frame or not depth_frame:
            continue

        # Преобразуем в numpy
        color_image = np.asanyarray(color_frame.get_data())
        depth_image = np.asanyarray(depth_frame.get_data())

        # Показываем изображение
        cv2.imshow('Color Image', color_image)

        # При нажатии 's' — отправляем кадр на сервер
        key = cv2.waitKey(1)
        if key == ord('s'):
            print("📤 Отправка кадра на сервер...")

            # Кодируем в JPEG
            _, img_encoded = cv2.imencode('.jpg', color_image)
            files = {'image': ('frame.jpg', io.BytesIO(img_encoded.tobytes()), 'image/jpeg')}

            response = requests.post(SERVER_URL, files=files)
            print("Ответ сервера:", response.text)

        elif key == ord('q'):
            break

finally:
    pipeline.stop()
    cv2.destroyAllWindows()
