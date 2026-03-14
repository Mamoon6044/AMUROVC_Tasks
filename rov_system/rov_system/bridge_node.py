import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, Joy, Imu
from cv_bridge import CvBridge
import cv2
import imagezmq
import simplejpeg
import numpy as np

class ROVBridge(Node):
    def __init__(self):
        super().__init__('rov_bridge')
        
        self.image_pub = self.create_publisher(Image, '/rov/camera_main', 10)

        self.imu_pub = self.create_publisher(Imu, '/rov/imu', 10)
        
        self.joy_sub = self.create_subscription(Joy, '/joy', self.joy_callback, 10)
        
        self.image_hub = imagezmq.ImageHub()
        self.bridge = CvBridge()
        

        self.current_mode = 0
        self.last_l1_state = 0

        self.mode_map = {
            0: b'LIGHTS_OFF', 1: b'MODE_1', 2: b'MODE_2', 3: b'MODE_3', 4: b'MODE_4'
        }
        
        # Button Mapping (L1/R1)
        # Note: These indices (4, 5) are standard for PS4 on ROS. 
        # If they don't work, we can check your joystick mapping.
        self.BTN_L1 = 4 
        self.BTN_R1 = 5

        # Run the receive loop fast (1000Hz check)
        self.timer = self.create_timer(0.001, self.receive_zmq)
        self.get_logger().info("Bridge Online. Waiting for Video...")

    def joy_callback(self, msg):
        try:
            btn_toggle = msg.buttons[self.BTN_L1]
            btn_kill = msg.buttons[self.BTN_R1]
            
            # Logic: Only switch on button PRESS (rising edge)
            if btn_toggle == 1 and self.last_l1_state == 0:
                self.current_mode = 1 if self.current_mode == 0 else (self.current_mode % 4) + 1
                self.get_logger().info(f"LIGHTS MODE: {self.current_mode}")
            
            if btn_kill == 1:
                self.current_mode = 0
                self.get_logger().info("LIGHTS KILLED")

            self.last_l1_state = btn_toggle
        except IndexError:
            pass # Ignore if controller disconnects briefly

    def receive_zmq(self):
        try:
            # A. Receive Data
            # 'metadata' is the dictionary from your Pi (contains "telemetry" and "name")
            metadata, jpg_buffer = self.image_hub.recv_jpg()
            
            # B. Publish Video
            image = simplejpeg.decode_jpeg(jpg_buffer, colorspace='BGR')
            img_msg = self.bridge.cv2_to_imgmsg(image, encoding="bgr8")
            img_msg.header.stamp = self.get_clock().now().to_msg()
            self.image_pub.publish(img_msg)

            # C. Publish Telemetry (For Recording)
            if isinstance(metadata, dict) and 'telemetry' in metadata:
                tel = metadata['telemetry']
                imu_msg = Imu()
                imu_msg.header.stamp = self.get_clock().now().to_msg()
                
                # Extract your data and put it into the ROS message
                imu_msg.angular_velocity.x = float(tel.get('gx', 0))
                imu_msg.angular_velocity.y = float(tel.get('gy', 0))
                imu_msg.angular_velocity.z = float(tel.get('gz', 0))
                imu_msg.linear_acceleration.x = float(tel.get('ax', 0))
                imu_msg.linear_acceleration.y = float(tel.get('ay', 0))
                imu_msg.linear_acceleration.z = float(tel.get('az', 0))
                
                self.imu_pub.publish(imu_msg)

            # D. Send Command Back
            # This controls the lights on the Pi
            command = self.mode_map.get(self.current_mode, b'LIGHTS_OFF')
            self.image_hub.send_reply(command)
            
        except Exception as e:
            # If ZMQ fails briefly, reply to keep the loop alive
            # self.get_logger().warn(f"ZMQ Error: {e}")
            self.image_hub.send_reply(b'ERROR')

def main(args=None):
    rclpy.init(args=args)
    node = ROVBridge()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()