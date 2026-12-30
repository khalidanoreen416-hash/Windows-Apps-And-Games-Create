import os
from PIL import Image, ImageDraw

def create_icons():
    # 1. FastDownloader Pro Icon (Blue)
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#0078D7")
    draw.rectangle(((108, 55), (148, 135)), fill="white")
    draw.polygon(((70, 130), (186, 130), (128, 190)), fill="white")
    draw.rounded_rectangle(((65, 198), (191, 216)), radius=8, fill="white")
    img.save("app.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    os.makedirs("extension", exist_ok=True)
    for s in (16, 48, 128):
        resized = img.resize((s, s), Image.Resampling.LANCZOS)
        resized.save(f"extension/icon{s}.png", format="PNG")

    # 2. RAM Optimizer Pro Icon (Green Rocket / Bolt)
    img2 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw2 = ImageDraw.Draw(img2)
    draw2.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#059669")
    # Lightning Bolt
    draw2.polygon(((142, 42), (75, 138), (125, 138), (110, 214), (182, 115), (132, 115)), fill="white")
    img2.save("optimizer.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

if __name__ == "__main__":
    create_icons()
