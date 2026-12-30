import os
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

class MediaEngine:
    def __init__(self):
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    def _prepare_slide(self, img_path, title_text, price_text, out_png):
        # Create 1080x1920 (9:16 Vertical Shorts/Reels Frame)
        W, H = 1080, 1920
        canvas = Image.new("RGB", (W, H), "#0F172A")
        draw = ImageDraw.Draw(canvas)

        # Load and fit product photo cleanly in center
        src = Image.open(img_path).convert("RGB")
        src.thumbnail((960, 1250), Image.Resampling.LANCZOS)
        x = (W - src.width) // 2
        y = (H - src.height) // 2 - 60

        # White card frame around product
        draw.rounded_rectangle(((x - 16, y - 16), (x + src.width + 16, y + src.height + 16)), radius=28, fill="#FFFFFF")
        canvas.paste(src, (x, y))

        # Top Promo Badge
        if title_text:
            draw.rounded_rectangle(((80, 90), (W - 80, 195)), radius=24, fill="#F59E0B")
            font_lg = ImageFont.load_default()
            draw.text((120, 130), title_text[:45].upper(), fill="#0F172A", font=font_lg)

        # Bottom Price / Call-to-Action Banner
        if price_text:
            draw.rounded_rectangle(((80, H - 250), (W - 80, H - 120)), radius=24, fill="#10B981")
            font_lg = ImageFont.load_default()
            draw.text((120, H - 198), price_text[:45], fill="#FFFFFF", font=font_lg)

        canvas.save(out_png, "PNG")

    def create_shorts_videos(self, image_paths, out_folder, duration_sec=5, title_text="", price_text="", music_path="", on_progress=None):
        os.makedirs(out_folder, exist_ok=True)
        created = 0
        total = len(image_paths)

        for idx, img_path in enumerate(image_paths, start=1):
            base_name = os.path.splitext(os.path.basename(img_path))[0]
            # Auto-extract title/price from filename if user left boxes empty (e.g. Earbuds_Rs1340.webp)
            auto_title = title_text.strip() or base_name.replace("_", " ").replace("-", " ")
            auto_price = price_text.strip()

            temp_slide = os.path.join(tempfile.gettempdir(), f"slide_{idx}.png")
            out_mp4 = os.path.join(out_folder, f"{base_name}_Shorts.mp4")

            self._prepare_slide(img_path, auto_title, auto_price, temp_slide)

            # Smooth zoompan effect + H.264 MP4 output
            vf = f"zoompan=z='min(zoom+0.0015,1.15)':d={duration_sec*25}:s=1080x1920:fps=25"
            cmd = [self.ffmpeg_exe, "-y", "-loop", "1", "-i", temp_slide]

            if music_path and os.path.exists(music_path):
                cmd.extend(["-i", music_path, "-shortest"])

            cmd.extend([
                "-vf", vf,
                "-c:v", "libx264",
                "-t", str(duration_sec),
                "-pix_fmt", "yuv420p",
                "-preset", "ultrafast",
                out_mp4
            ])

            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000)
            if os.path.exists(temp_slide):
                os.remove(temp_slide)

            if os.path.exists(out_mp4):
                created += 1
            if on_progress:
                on_progress(idx, total, base_name)

        return created

    def batch_convert_images(self, image_paths, out_folder, max_width=1080, watermark=""):
        os.makedirs(out_folder, exist_ok=True)
        count = 0
        for img_path in image_paths:
            base_name = os.path.splitext(os.path.basename(img_path))[0]
            out_jpg = os.path.join(out_folder, f"{base_name}_Optimized.jpg")
            img = Image.open(img_path).convert("RGB")
            if img.width > max_width:
                ratio = max_width / float(img.width)
                new_h = int(float(img.height) * ratio)
                img = img.resize((max_width, new_h), Image.Resampling.LANCZOS)

            if watermark.strip():
                draw = ImageDraw.Draw(img)
                draw.rectangle(((15, img.height - 45), (320, img.height - 15)), fill="#000000")
                draw.text((24, img.height - 36), watermark.strip()[:35], fill="#FFFFFF")

            img.save(out_jpg, "JPEG", quality=88, optimize=True)
            count += 1
        return count
