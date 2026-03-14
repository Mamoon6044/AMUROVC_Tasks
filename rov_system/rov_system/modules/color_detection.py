import cv2
import numpy as np
from .preprocessing import white_balance, contrast_enhancement

RED = True
def process_frame_for_color(frame):
    """Processes a single frame passed from the multiprocessing queue."""
    if frame is None:
        return None
    
    height, width = frame.shape[:2]
    contour_area_threshold = 3000

    # 1. Apply preprocessing
    processed_frame = white_balance(frame)
    processed_frame = contrast_enhancement(processed_frame)
    
    # 2. Convert to HSV
    hsv_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2HSV)

    # 3. Define color ranges
    lower_green = np.array([40, 100, 50]) 
    upper_green = np.array([80, 255, 255])#
    lower_red1 = np.array([0, 70, 20])    # Low saturation & low brightness
    upper_red1 = np.array([10, 255, 255]) # High saturation & high brightness

# Range 2: Covers the end of the Hue circle
    lower_red2 = np.array([160, 70, 20])
    upper_red2 = np.array([180, 255, 255])
    
    # 4. Create and clean masks
    red_mask = cv2.bitwise_or(cv2.inRange(hsv_frame, lower_red1, upper_red1),
                              cv2.inRange(hsv_frame, lower_red2, upper_red2))
    green_mask = cv2.inRange(hsv_frame, lower_green, upper_green)
    
    kernel = np.ones((7, 7), np.uint8)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)
    green_mask = cv2.morphologyEx(green_mask, cv2.MORPH_OPEN, kernel)
    green_mask = cv2.morphologyEx(green_mask, cv2.MORPH_CLOSE, kernel)

    # 5. Pixel counting for text label
    red_pixels = cv2.countNonZero(red_mask)
    green_pixels = cv2.countNonZero(green_mask)


    # 6. Find and draw contours
    
    color_info = [("Red", red_mask, (0, 0, 255)), ("Green", green_mask, (0, 255, 0))]
    

    for name, mask, bgr in color_info:
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            if cv2.contourArea(contour) > contour_area_threshold:
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(processed_frame, (x, y), (x + w, y + h), bgr, 4)
                cv2.putText(processed_frame, name, (x, y - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, bgr, 2)

    # 7. Determine status text
    if red_pixels > green_pixels and red_pixels > 1000:
        det_color, det_val = "Red", (0, 0, 255)
    elif green_pixels > red_pixels and green_pixels > 1000:
        det_color, det_val = "Green", (0, 255, 0)
    else:
        det_color, det_val = "None", (255, 255, 255)
        
    cv2.putText(processed_frame, f"Color: {det_color}", (18, height - 15),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, det_val, 3)

    return processed_frame