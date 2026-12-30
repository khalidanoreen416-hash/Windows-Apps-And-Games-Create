import os
from PIL import Image, ImageDraw

def create_icons():
    size = 256

    # 1. FastDownloader Pro Icon (Blue)
    img1 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    d1.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#0078D7")
    d1.rectangle(((108, 55), (148, 135)), fill="white")
    d1.polygon(((70, 130), (186, 130), (128, 190)), fill="white")
    d1.rounded_rectangle(((65, 198), (191, 216)), radius=8, fill="white")
    img1.save("app.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    os.makedirs("extension", exist_ok=True)
    for s in (16, 48, 128):
        resized = img1.resize((s, s), Image.Resampling.LANCZOS)
        resized.save(f"extension/icon{s}.png", format="PNG")

    # 2. RAM Optimizer Pro Icon (Green Bolt)
    img2 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    d2.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#059669")
    d2.polygon(((142, 42), (75, 138), (125, 138), (110, 214), (182, 115), (132, 115)), fill="white")
    img2.save("optimizer.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    # 3. Jarvis Assistant Pro Icon (Purple AI Core)
    img3 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(img3)
    d3.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#7C3AED")
    d3.ellipse(((56, 56), (200, 200)), outline="white", width=16)
    d3.ellipse(((98, 98), (158, 158)), fill="white")
    img3.save("jarvis.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    # 4. Bulk Video & Image Creator Icon (Amber Play Triangle)
    img4 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d4 = ImageDraw.Draw(img4)
    d4.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#D97706")
    d4.polygon(((88, 66), (88, 190), (192, 128)), fill="white")
    img4.save("media.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    # 5. ChromeOS Launcher Pro Icon (Sky Blue Concentric Ring)
    img5 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d5 = ImageDraw.Draw(img5)
    d5.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#0284C7")
    d5.ellipse(((48, 48), (208, 208)), outline="white", width=18)
    d5.ellipse(((92, 92), (164, 164)), fill="#38BDF8", outline="white", width=10)
    img5.save("launcher.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

if __name__ == "__main__":
    create_icons()
