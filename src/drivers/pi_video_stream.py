from picamera2 import Picamera2
from picamera2.outputs import FileOutput
from picamera2.encoders import JpegEncoder, MJPEGEncoder #for rpi4
import io, asyncio
from fastapi import FastAPI

class FrameBuffer(io.BufferedIOBase):   # looks like a file, but is actually a buffer that stores the latest frame from the camera
    def __init__(self, loop):
        self.loop = loop              # FastAPI's event loop (lifecycle)
        self.frame = b""              # latest JPEG, empty at first
        self.ready = asyncio.Event()  # signals "a new frame arrived"

    def write(self, buf):   #is called by encoder of picamera2 when it want to write a new frame as a file
        self.loop.call_soon_threadsafe(self._publish_frame, buf)
        return len(buf)

    def _publish_frame(self, buf):
        self.frame = buf
        self.ready.set()  # signal that a new frame is ready
        self.ready.clear()  # reset the event for the next frame

    async def next_frame(self): #gets stream to html
        await self.ready.wait()     #waits until a new frame is ready
        return self.frame           # used byt the /video-stream endpoint to get the latest frame

class Camera_wrapper:
    def __init__(self, cam_output: FrameBuffer, encoder_type: str):
        self.cam_output = cam_output
        self.picam2 = Picamera2()
        camera_config = self.picam2.create_video_configuration()
        self.picam2.configure(camera_config)

        # choose encoder based on the board type
        self.encoder_type = None
        if encoder_type == "hw_mjpeg_accel":
           self.encoder_type = MJPEGEncoder()
        elif encoder_type == "cpu_mjpeg":
            self.encoder_type = JpegEncoder()
        self.picam2.start_recording(self.encoder_type, FileOutput(cam_output))
        

    def stop(self):
        self.picam2.stop_recording()
        self.picam2.close()

    async def get_video_stream(self):
        while True:
            frame = await self.cam_output.next_frame()
            yield (
                b"--frame\r\nContent-Type: image/jpeg\r\n"
                + f"Content-Length: {len(frame)}\r\n\r\n".encode()
                + frame
                + b"\r\n"
            )

