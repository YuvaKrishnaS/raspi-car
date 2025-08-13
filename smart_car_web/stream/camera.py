# stream/camera.py (Corrected)

from picamera2 import Picamera2
import cv2
import numpy as np
import threading
import time # Import time for potential delays

class VideoCamera:
    # Class-level variable to hold the single instance of VideoCamera
    _instance = None
    # Class-level variable to hold the single Picamera2 object
    _picam2_instance = None
    # A lock to ensure thread-safe initialization (important for web servers)
    _camera_lock = threading.Lock()
    # A flag to track if the camera is properly initialized and running
    _is_camera_running = False

    def __new__(cls, *args, **kwargs):
        # This method is called before __init__ and controls instance creation.
        # It ensures that only one instance of VideoCamera exists.
        if cls._instance is None:
            with cls._camera_lock: # Protect instance creation
                if cls._instance is None: # Double-check after acquiring lock
                    cls._instance = super(VideoCamera, cls).__new__(cls)
                    # Initialize the actual camera here, only once
                    cls._instance._initialize_picamera2()
        return cls._instance

    def _initialize_picamera2(self):
        # This method will be called only once when the first VideoCamera instance is created.
        if not VideoCamera._is_camera_running:
            try:
                print("Attempting to initialize Picamera2 globally...")
                VideoCamera._picam2_instance = Picamera2()
                config = VideoCamera._picam2_instance.create_video_configuration(main={"format": 'RGB888', "size": (640, 480)})
                VideoCamera._picam2_instance.configure(config)
                VideoCamera._picam2_instance.start()
                VideoCamera._is_camera_running = True
                print("Picamera2 initialized and started successfully as singleton.")
            except Exception as e:
                print(f"ERROR: Failed to initialize Picamera2 (singleton): {e}")
                VideoCamera._is_camera_running = False
                VideoCamera._picam2_instance = None # Ensure it's cleared if init fails
                raise RuntimeError("Camera initialization failed, check logs.") from e
        else:
            print("Picamera2 already initialized (singleton).")

    # The __init__ method for VideoCamera can be empty or used for other instance-specific setup
    def __init__(self):
        # If you had any instance-specific variables that need setting every time
        # VideoCamera() is called, you'd put them here.
        # For camera access, it's handled by the singleton _initialize_picamera2.
        pass

    def get_frames(self):
        # This method uses the single, globally managed Picamera2 instance.
        if not VideoCamera._is_camera_running or VideoCamera._picam2_instance is None:
            print("Camera is not running or not initialized. Attempting re-initialization within get_frames.")
            # Try to re-initialize if it somehow stopped or failed previously
            try:
                self._initialize_picamera2()
                if not VideoCamera._is_camera_running: # Still not running after re-init attempt
                    raise RuntimeError("Camera failed to re-initialize for streaming.")
            except Exception as e:
                print(f"Critical error: Camera not available for streaming after re-init attempt: {e}")
                return # Cannot yield frames if camera isn't ready

        while True:
            try:
                # Capture frame from the single Picamera2 instance
                frame = VideoCamera._picam2_instance.capture_array()
                _, jpeg = cv2.imencode('.jpg', frame)
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
                # Add a small delay to avoid overwhelming the system/network
                time.sleep(0.03) # ~30 frames per second if processing is fast
            except Exception as e:
                print(f"Error capturing/encoding frame: {e}. Attempting to stop camera.")
                with VideoCamera._camera_lock:
                    if VideoCamera._is_camera_running and VideoCamera._picam2_instance is not None:
                        try:
                            VideoCamera._picam2_instance.stop()
                            print("Picamera2 stopped due to error during streaming.")
                        except Exception as stop_e:
                            print(f"Error stopping Picamera2: {stop_e}")
                        finally:
                            VideoCamera._is_camera_running = False
                            VideoCamera._picam2_instance = None # Clear reference
                # Break the loop so Flask knows the generator is done for this request
                break

# Add a cleanup function to be called when the Flask app shuts down
def cleanup_camera():
    with VideoCamera._camera_lock:
        if VideoCamera._picam2_instance is not None and VideoCamera._is_camera_running:
            print("Performing final camera cleanup.")
            try:
                VideoCamera._picam2_instance.stop()
            except Exception as e:
                print(f"Error during final camera stop: {e}")
            VideoCamera._is_camera_running = False
            VideoCamera._picam2_instance = None # Clear reference
