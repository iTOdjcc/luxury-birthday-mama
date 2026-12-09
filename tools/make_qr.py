"""Создаёт qr-phone.png со ссылкой на текущий локальный адрес сайта."""

import socket
from pathlib import Path

import qrcode


def lan_ip() -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


ip = lan_ip()
url = f"http://{ip}:8765/"

qr = qrcode.QRCode(
    error_correction=qrcode.constants.ERROR_CORRECT_M,
    box_size=12,
    border=4,
)
qr.add_data(url)
qr.make(fit=True)

image = qr.make_image(fill_color="#C5A45A", back_color="#080808").convert("RGB")
output = Path(__file__).resolve().parent.parent / "qr-phone.png"
image.save(output)

print(f"{url} -> {output} ({image.size[0]}x{image.size[1]})")
