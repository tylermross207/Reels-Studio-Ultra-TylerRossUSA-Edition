#!/usr/bin/env python3
# Generate sample assets for Reels Studio Ultra

from PIL import Image, ImageDraw, ImageFont
import os

os.makedirs("assets/backgrounds", exist_ok=True)

# Generate a gold gradient background
img = Image.new("RGB", (2160, 3840), (0, 0, 0))
draw = ImageDraw.Draw(img)
for y in range(3840):
    r = int(212 * (1 - y / 3840))
    g = int(175 * (1 - y / 3840))
    b = 55
    draw.line((0, y, 2160, y), fill=(r, g, b))

img.save("assets/backgrounds/gold_gradient.jpg")

# Generate a black background
img2 = Image.new("RGB", (2160, 3840), (0, 0, 0))
img2.save("assets/backgrounds/black.jpg")

print("Assets generated!")
