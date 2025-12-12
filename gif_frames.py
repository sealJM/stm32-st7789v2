from PIL import Image, ImageSequence
import os
import numpy as np

# Open GIF
gif = Image.open("1x.gif")

output_dir = "frames_raw2"
os.makedirs(output_dir, exist_ok=True)

def rgb888_to_rgb666(arr):
    """
    Convert 8-bit RGB888 -> RGB666 by keeping the top 6 bits.
    Input: arr shape (H, W, 3), dtype=uint8
    Output: raw bytes (H*W*3)
    """
    r = (arr[..., 0] >> 2) << 2  # keep top 6 bits
    g = (arr[..., 1] >> 2) << 2
    b = (arr[..., 2] >> 2) << 2
    rgb666 = np.stack([r, g, b], axis=-1)
    return rgb666.tobytes()

frames = []
for frame in ImageSequence.Iterator(gif):
    # Convert to RGBA to preserve transparency
    frame = frame.convert("RGBA")
    
    # Create a black background
    black_bg = Image.new("RGBA", frame.size, (0, 0, 0, 255))
    
    # Paste the frame onto the black background using its alpha channel as mask
    black_bg.paste(frame, (0, 0), frame)
    
    # Convert to RGB if you want no alpha channel
    rgb = black_bg.convert("RGB")
    arr = np.array(rgb, dtype=np.uint8)
    raw_bytes = rgb888_to_rgb666(arr)
    raw_bytes = bytes([i ^ 0xFF for i in raw_bytes])
    frames.append(raw_bytes)
    

for i in range(0, len(frames), 3):
    filename = os.path.join(output_dir, f"{int(i/3)}.bin")
    with open(filename, "wb") as file:
        file.write(frames[i])

# width, height = 28, 28  # example
# with open("./frames_raw2/12.bin", "rb") as f:
#     data = f.read()

# arr = np.frombuffer(data, dtype=np.uint8).reshape((height, width, 3))
# print(arr)
# img = Image.fromarray(arr, "RGB")
# img.show()