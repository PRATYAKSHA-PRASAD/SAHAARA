"""Create the synthetic public-scene fixture used by the PWA smoke test."""
import av
from pathlib import Path
video=Path("../demo-street-test.mp4")
if video.exists(): raise SystemExit("Fixture already exists")
from PIL import Image
im=Image.open('sample-street.png').convert('RGB').resize((512,512))
with av.open(str(video),'w') as file:
 stream=file.add_stream('libx264',rate=10)
 stream.cctx.width=stream.cctx.height=512
 stream.cctx.pix_fmt='yuv420p'
 for i in range(20):
  for packet in stream.encode(av.VideoFrame.from_image(im)):file.mux(packet)
 for packet in stream.encode():file.mux(packet)
