import sys
import math
import serial
import time
from PySide6.QtCore import QSize, Qt, QPointF, QTimer
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtGui import QPainter, QColor, QPen

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Pro Radar System")
        self.setFixedSize(QSize(720, 720))
        self.setStyleSheet("background-color: #0A0F11;")

        self.sweep_angle = 0
        self.line_data = [1.0 for _ in range(360)] 
        self.alpha_data = [0 for _ in range(360)]
        self.decay_rate = 1
        try:
            #only change COM3 when needed
            self.arduino = serial.Serial("COM3", 9600, timeout=0.1)
            time.sleep(2)
        except Exception as e:
            print(f"Serial Error: {e}")
            sys.exit(1)

        self.timer = QTimer()
        self.timer.timeout.connect(self.process_frame)
        self.timer.start(16) 

    def update_radar_data(self, angle, distance_pct):
        idx = int(angle) % 360
        self.line_data[idx] = max(0.0, min(1.0, distance_pct))
        self.alpha_data[idx] = 255
        self.sweep_angle = idx 

    def process_frame(self):
        if self.arduino.in_waiting > 0:
            try:
                line = self.arduino.readline().decode('utf-8').strip()
                if ":" in line and ";" in line:
                    clean_data = line.replace(";", "")
                    parts = clean_data.split(":")
                    if len(parts) == 4:
                        current_step = int(parts[0])
                        steps_per_revolution = int(parts[1])
                        angle = (current_step / steps_per_revolution) * 360
                        distance = int(parts[2])
                        max_distance = int(parts[3])
                        dist_pct = distance / max_distance
                        if distance <= 0: dist_pct = 1.0
                        
                        self.update_radar_data(angle, dist_pct)
            except Exception as e:
                pass
        for i in range(360):
            if self.alpha_data[i] > 5:
                self.alpha_data[i] -= self.decay_rate
            else:
                self.alpha_data[i] = 5
        
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        margin = 60 
        size = min(self.width(), self.height()) - (margin * 2)
        center_x = self.width() / 2
        center_y = self.height() / 2
        max_radius = size / 2

        # for circles
        grid_pen = QPen(QColor("#152225"), 1)
        painter.setPen(grid_pen)
        for r in range(1, 5):
            radius = (max_radius / 4) * r
            painter.drawEllipse(QPointF(center_x, center_y), radius, radius)

        # render the 360 lines
        for angle in range(360):
            alpha = self.alpha_data[angle]
            pct = self.line_data[angle]
            
            rad = math.radians(angle - 90)
            
            # split at obstacle (half red half green)
            split_x = center_x + (max_radius * pct) * math.cos(rad)
            split_y = center_y + (max_radius * pct) * math.sin(rad)
            
            end_x = center_x + max_radius * math.cos(rad)
            end_y = center_y + max_radius * math.sin(rad)

            # red for obstacle
            painter.setPen(QPen(QColor(0, 255, 120, alpha), 2))
            painter.drawLine(QPointF(center_x, center_y), QPointF(split_x, split_y))

            # green for clear
            painter.setPen(QPen(QColor(255, 40, 40, int(alpha * 0.2)), 1))
            painter.drawLine(QPointF(split_x, split_y), QPointF(end_x, end_y))

        # compasss directions (0, 90, 180, 270)
        painter.setPen(QColor("#455A64"))
        painter.drawText(int(center_x - 10), int(center_y - max_radius - 10), "0°")
        painter.drawText(int(center_x + max_radius + 5), int(center_y + 5), "90°")
        painter.drawText(int(center_x - 15), int(center_y + max_radius + 20), "180°")
        painter.drawText(int(center_x - max_radius - 30), int(center_y + 5), "270°")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())