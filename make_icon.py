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
        img1.resize((s, s), Image.Resampling.LANCZOS).save(f"extension/icon{s}.png", format="PNG")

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

    # 4. Bulk Video & Image Creator Icon (Amber Play)
    img4 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d4 = ImageDraw.Draw(img4)
    d4.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#D97706")
    d4.polygon(((88, 66), (88, 190), (192, 128)), fill="white")
    img4.save("media.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    # 5. ChromeOS Launcher Pro Icon (4-Color Chrome Ring)
    img5 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d5 = ImageDraw.Draw(img5)
    d5.ellipse(((12, 12), (244, 244)), fill="#FFFFFF")
    d5.pieslice(((22, 22), (234, 234)), start=210, end=330, fill="#EA4335")
    d5.pieslice(((22, 22), (234, 234)), start=330, end=90, fill="#FBBC05")
    d5.pieslice(((22, 22), (234, 234)), start=90, end=210, fill="#34A853")
    d5.ellipse(((72, 72), (184, 184)), fill="#4285F4", outline="white", width=12)
    img5.save("launcher.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    # 6. Neon Rush 3D Game Icon (game.ico)
    img6 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d6 = ImageDraw.Draw(img6)
    d6.rounded_rectangle(((12, 12), (244, 244)), radius=55, fill="#E11D48")
    d6.rounded_rectangle(((52, 85), (204, 175)), radius=35, fill="white")
    d6.rectangle(((82, 118), (114, 142)), fill="#E11D48")
    d6.rectangle(((92, 108), (104, 152)), fill="#E11D48")
    d6.ellipse(((152, 112), (176, 136)), fill="#0284C7")
    img6.save("game.ico", format="ICO", sizes=((256, 256), (128, 128), (64, 64), (32, 32), (16, 16)))

    # 7. Crisp App Icons for ChromeOS Shelf
    os.makedirs("shelf_icons", exist_ok=True)
    S = 128

    img5.resize((S, S), Image.Resampling.LANCZOS).save("shelf_icons/chrome.png")

    yt = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dy = ImageDraw.Draw(yt)
    dy.rounded_rectangle(((8, 22), (120, 106)), radius=24, fill="#FF0000")
    dy.polygon(((50, 44), (50, 84), (86, 64)), fill="white")
    yt.save("shelf_icons/youtube.png")

    tt = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dt = ImageDraw.Draw(tt)
    dt.ellipse(((8, 8), (120, 120)), fill="#111827", outline="#374151", width=3)
    dt.rectangle(((62, 32), (74, 82)), fill="#25F4EE")
    dt.ellipse(((38, 66), (72, 98)), outline="#FE2C55", width=10)
    dt.pieslice(((62, 26), (98, 62)), start=0, end=90, fill="#FE2C55")
    tt.save("shelf_icons/tiktok.png")

    ig = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    di = ImageDraw.Draw(ig)
    di.rounded_rectangle(((10, 10), (118, 118)), radius=30, fill="#E1306C")
    di.rounded_rectangle(((26, 26), (102, 102)), radius=20, outline="white", width=7)
    di.ellipse(((44, 44), (84, 84)), outline="white", width=7)
    di.ellipse(((84, 34), (93, 43)), fill="white")
    ig.save("shelf_icons/instagram.png")

    wa = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wa)
    dw.ellipse(((10, 10), (118, 118)), fill="#25D366")
    dw.polygon(((18, 112), (32, 84), (48, 100)), fill="#25D366")
    dw.ellipse(((32, 32), (96, 96)), outline="white", width=9)
    wa.save("shelf_icons/whatsapp.png")

    fl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    df = ImageDraw.Draw(fl)
    df.ellipse(((8, 8), (120, 120)), fill="#1A73E8")
    df.rounded_rectangle(((30, 42), (98, 90)), radius=8, fill="white")
    df.rectangle(((30, 36), (62, 48)), fill="#D2E3FC")
    fl.save("shelf_icons/files.png")

    st = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ds = ImageDraw.Draw(st)
    ds.ellipse(((8, 8), (120, 120)), fill="#3C4043")
    ds.ellipse(((36, 36), (92, 92)), outline="#8AB4F8", width=10)
    ds.ellipse(((54, 54), (74, 74)), fill="white")
    st.save("shelf_icons/app.png")

if __name__ == "__main__":
    create_icons()
