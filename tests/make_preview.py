"""Make a labeled comparison using actual emulator screenshots."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
font_path = Path("C:/Windows/Fonts/msyh.ttc")
canvas = Image.new("RGB", (1216, 1050), "#101b29")
draw = ImageDraw.Draw(canvas)
font = lambda size: ImageFont.truetype(str(font_path), size)
draw.text((44, 28), "白子 · Live2D 超级壁纸", font=font(32), fill="#edf5fc")
draw.text((44, 78), "静态俯视光环 → 角色 / 锁屏小景 → 桌面放大 / 恢复初版底部装饰",
          font=font(18), fill="#9bafc2")
for x, filename, label in (
    (44, "scene-aod-final.png", "息屏构图 · 静态俯视光环"),
    (428, "scene-lock-final.png", "锁屏 · 小景"),
    (812, "scene-desk-final.png", "桌面 · 放大至原锁屏比例"),
):
    draw.text((x, 124), label, font=font(20), fill="#6de8df")
    screen = Image.open(ROOT / "tests" / filename).convert("RGB")
    screen = screen.resize((360, 800), Image.Resampling.LANCZOS)
    canvas.paste(screen, (x, 164))
    draw.rounded_rectangle((x-1, 163, x+360, 964), radius=10,
                           outline="#3d576a", width=2)
draw.text((44, 987), "原生渲染实录 · Android 16 模拟器；真实息屏显示须在 K90 系统息屏版上复测。",
          font=font(17), fill="#9bafc2")
output = ROOT / "dist/预览.png"
canvas.save(output)
print(output)
