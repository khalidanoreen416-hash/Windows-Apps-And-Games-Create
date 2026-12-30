import os
from PIL import Image, ImageDraw

def create_icons():
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded Blue Background
    draw.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#0078D7")

    # White Downward Arrow
    draw.rectangle(((108, 55), (148, 135)), fill="white")
    draw.polygon(((70, 130), (186, 130), (128, 190)), fill="white")

    # Bottom Tray Bar
    draw.rounded_rectangle(((65, 198), (191, 216)), radius=8, fill="white")

    # Save Windows ICO
    img.save("app.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    # Save Browser Extension PNG Icons
    os.makedirs("extension", exist_ok=True)
    for s in (16, 48, 128):
        resized = img.resize((s, s), Image.Resampling.LANCZOS)
        resized.save(f"extension/icon{s}.png", format="PNG")

if __name__ == "__main__":
    create_icons()
