import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

from .modules.qr_scan import QRScanner

class QRProcessor(Node):
    def __init__(self):
        super().__init__('qr_processor')
        
        # 1. Initialize the Scanner ONCE (Load models here)
        self.scanner = QRScanner()
        self.get_logger().info("QR Scanner Model Loaded")

        # 2. Subscribe to the video feed
        self.subscription = self.create_subscription(
            Image,
            '/rov/camera_main',
            self.listener_callback,
            10)
            
        # 3. Publisher for the video with Green Boxes drawn on it
        self.result_pub = self.create_publisher(Image, '/rov/qr_debug', 10)
        self.bridge = CvBridge()

    def listener_callback(self, msg):
        # A. Convert ROS message to OpenCV image
        frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        
        # B. Run the Scanner
        # Note: Your qr_scan.py returns TWO things: (frame, data_list)
        processed_frame, found_data = self.scanner.process_frame(frame)
        
        # C. Log if we found something (Optional, but helpful)
        if found_data:
            # Join the list into a string to print it
            codes = ", ".join([str(d) for d in found_data if d])
            if codes:
                self.get_logger().info(f"QR FOUND: {codes}")

        # D. Publish the image (now with boxes drawn on it)
        if processed_frame is not None:
            out_msg = self.bridge.cv2_to_imgmsg(processed_frame, "bgr8")
            self.result_pub.publish(out_msg)

def main(args=None):
    rclpy.init(args=args)
    node = QRProcessor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()