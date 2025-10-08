from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os, io

def text_img(text, width, font_name, font_size, color, pad, bg, radius, align):
    try:
        font = ImageFont.truetype(os.path.join("assets", font_name), font_size)
    except:
        font = ImageFont.load_default()
    lines = []
    words = text.split()
    line = ""
    for w in words:
        if font.getlength(line + w + " ") <= width - pad*2:
            line += w + " "
        else:
            lines.append(line); line = w + " "
    lines.append(line)
    tw, th = width, (font_size+10)*len(lines) + pad*2
    img = Image.new("RGBA", (tw, th), bg)
    d = ImageDraw.Draw(img)
    y = pad
    for l in lines:
        w = font.getlength(l)
        x = (tw - w)/2 if align=="center" else pad
        d.text((x, y), l.strip(), font=font, fill=color)
        y += font_size + 10
    return img.filter(ImageFilter.GaussianBlur(0.3))

def grade_teal_orange(frame):
    arr = np.array(frame).astype(float)
    arr[...,0] *= 1.1; arr[...,2] *= 0.9
    return np.clip(arr,0,255).astype('uint8')

def grade_noir(frame):
    g = np.array(frame).mean(axis=2, keepdims=True)
    return np.repeat(g,3,axis=2).astype('uint8')

def grade_gold(frame):
    arr = np.array(frame).astype(float)
    arr[...,0] *= 1.05; arr[...,1] *= 1.02
    return np.clip(arr,0,255).astype('uint8')

def grade_neon(frame):
    arr = np.array(frame).astype(float)
    arr[...,1] *= 1.2; arr[...,2] *= 1.1
    return np.clip(arr,0,255).astype('uint8')

def grade_vintage(frame):
    arr = np.array(frame).astype(float)
    arr[...,0] *= 0.9; arr[...,1] *= 1.1
    return np.clip(arr,0,255).astype('uint8')

def apply_lut(frame, lut_name):
    if lut_name == "TealOrange":
        return grade_teal_orange(frame)
    elif lut_name == "Noir":
        return grade_noir(frame)
    elif lut_name == "Gold":
        return grade_gold(frame)
    elif lut_name == "Neon":
        return grade_neon(frame)
    elif lut_name == "Vintage":
        return grade_vintage(frame)
    else:
        return frame
