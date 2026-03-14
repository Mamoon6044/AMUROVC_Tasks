import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2

from .modules.color_detection import process_frame_for_color

class VisionProcessor(Node):
    def __init__(self):
        super().__init__('vision_processor')
        
        self.subscription = self.create_subscription(
            Image,
            '/rov/camera_main',
            self.listener_callback,
            10)
            
        self.result_pub = self.create_publisher(Image, '/rov/vision_debug', 10)
        self.bridge = CvBridge()

    def listener_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        
        processed_frame = process_frame_for_color(frame)
        
        if processed_frame is not None:
            out_msg = self.bridge.cv2_to_imgmsg(processed_frame, "bgr8")
            self.result_pub.publish(out_msg)

def main(args=None):
    rclpy.init(args=args)
    node = VisionProcessor()
    rclpy.spin(node)
    rclpy.shutdown()
