from PIL import Image, ImageSequence
import os
import numpy as np

gif = Image.open("1x.gif")
width, height = gif.size

output_file = "frames_combined.bin"

def rgb888_to_rgb565(arr):
    arr = arr.astype(np.uint16)  # avoid overflow
    r = (arr[...,0]>>3).astype(np.uint16)
    g = (arr[...,1]>>2).astype(np.uint16)
    b = (arr[...,2]>>3).astype(np.uint16)

    pixel565 = (r << 11) | (g << 5) | b

    out = np.empty((arr.shape[0], arr.shape[1], 2), dtype=np.uint8)
    out[...,0] = pixel565 & 0xFF
    out[...,1] = (pixel565 >> 8) & 0xFF
    return out.tobytes()


all_frames = bytearray()

for i, frame in enumerate(ImageSequence.Iterator(gif)):
    if i % 2 != 0:      # skip half
        continue

    frame = frame.convert("RGBA")
    black_bg = Image.new("RGBA", frame.size, (0, 0, 0, 255))
    black_bg.paste(frame, (0, 0), frame)

    rgb = black_bg.convert("RGB")
    arr = np.array(rgb, dtype=np.uint8)

    raw_bytes = rgb888_to_rgb565(arr)

    all_frames += raw_bytes

print(len(all_frames))
for i in range(0, len(all_frames), 2):
    pass
with open(output_file, "wb") as f:
    f.write(all_frames)

print("Wrote:", output_file)
print("Frames kept:", (gif.n_frames + 1) // 2)
print("Bytes per frame:", width * height * 2)
