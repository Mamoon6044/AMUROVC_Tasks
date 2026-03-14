import cv2
import numpy as np

class QRScanner:
    def __init__(self):
        self.use_wechat = False
        try:
            # Try initializing WeChat Detector (Requires external model files)
            # Ensure these paths point to your actual .prototxt and .caffemodel files
            self.detector = cv2.wechat_qrcode_WeChatQRCode(
                "models/detect.prototxt", "models/detect.caffemodel",
                "models/sr.prototxt", "models/sr.caffemodel"
            )
            self.use_wechat = True
        except Exception as e:
            print(f"[INFO] WeChat QR models not found or error initializing: {e}")
            print("[INFO] Using standard OpenCV detector with Multi-Support.")
            self.detector = cv2.QRCodeDetector() # Fallback
            self.use_wechat = False

    def process_frame(self, frame):
        if frame is None: return None
        
        data_list = []
        points_list = []

        # --- Detect Multiple QR Codes ---
        if self.use_wechat:
            # WeChat returns (list_of_strings, list_of_points)
            # It naturally detects multiple codes
            try:
                data_list, points_list = self.detector.detectAndDecode(frame)
            except Exception:
                # Fallback if internal error occurs
                data_list, points_list = [], []
        else:
            # Standard OpenCV: Use detectAndDecodeMulti for multiple codes
            retval, decoded_info, points, _ = self.detector.detectAndDecodeMulti(frame)
            if retval:
                data_list = decoded_info
                points_list = points
            else:
                data_list, points_list = [], []

        # --- Draw Results Directly (No Tracking/IDs) ---
        if points_list is not None and len(points_list) > 0:
            for i, pts in enumerate(points_list):
                if pts is None: continue
                
                # Robustly handle data string availability
                qr_data = data_list[i] if i < len(data_list) else "Unknown"
                
                # Empty string check (sometimes happens with valid detection but decode fail)
                if not qr_data:
                    qr_data = "Undecoded"

                # Ensure points are integers and in the correct shape for polylines
                pts = np.array(pts).astype(int).reshape(-1, 1, 2)
                
                # Draw the bounding box
                cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
                
                # specific logic to find top-left corner for text placement
                # (pts is often [top-left, top-right, bottom-right, bottom-left])
                pt_color = (0, 255, 0)
                text_pos = (pts[0][0][0], pts[0][0][1] - 10)

                cv2.putText(frame, qr_data, text_pos,
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, pt_color, 2)

        return frame , data_list