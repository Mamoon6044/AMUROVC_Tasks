import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class Dashboard(Node):
    def __init__(self):
        super().__init__('dashboard')
        self.sub_raw = self.create_subscription(Image, '/rov/camera_main', self.raw_callback, 10)
        self.sub_vision = self.create_subscription(Image, '/rov/qr_debug', self.vision_callback, 10)
        self.bridge = CvBridge()

    def raw_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        cv2.imshow("Raw Feed", frame)
        cv2.waitKey(1)

    def vision_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        cv2.imshow("Detection", frame)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = Dashboard()
    rclpy.spin(node)
    rclpy.shutdown()