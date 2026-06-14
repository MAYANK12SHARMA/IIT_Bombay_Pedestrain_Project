import os
import cv2
import time

from collections import deque


class EventRecorder:

    def __init__(self):
        """
        Enterprise event recording system.
        """

        # Rolling frame buffer
        self.frame_buffer = deque(maxlen=150)

        # Recording state
        self.is_recording = False

        # Current writer
        self.video_writer = None

        # Recording end time
        self.recording_end_time = 0

    # =====================================
    # BUFFER FRAME
    # =====================================

    def buffer_frame(self, frame):
        """
        Store rolling frames.
        """

        self.frame_buffer.append(frame.copy())

    # =====================================
    # START EVENT RECORDING
    # =====================================

    def start_recording(self, fps, width, height, camera_name):
        """
        Trigger event recording.
        """

        # Prevent duplicate recording
        if self.is_recording:

            return

        print("[EVENT RECORDING STARTED]")

        # Create output directory
        os.makedirs("outputs/event_clips", exist_ok=True)

        # Timestamp filename
        timestamp = int(time.time())

        output_path = f"outputs/event_clips/" f"{camera_name}_{timestamp}.mp4"

        # Create writer
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        self.video_writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        # Write buffered frames
        for buffered_frame in self.frame_buffer:

            self.video_writer.write(buffered_frame)

        # Recording active
        self.is_recording = True

        # Record 5 more seconds
        self.recording_end_time = time.time() + 5

    # =====================================
    # PROCESS LIVE FRAME
    # =====================================

    def process_frame(self, frame):
        """
        Continue recording after alert.
        """

        if not self.is_recording:

            return

        # Write live frame
        self.video_writer.write(frame)

        # Stop recording
        if time.time() >= self.recording_end_time:

            print("[EVENT RECORDING STOPPED]")

            self.video_writer.release()

            self.video_writer = None

            self.is_recording = False
