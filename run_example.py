import base64
import os
import struct
import zlib

from avatar_pipeline import AvatarUpload, process_avatar
from infrai_client import InfraiClient


def sample_png() -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    width = height = 128
    row = b"\x00" + bytes((42, 130, 170)) * width
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(row * height))
        + chunk(b"IEND", b"")
    )


def main() -> None:
    client = InfraiClient(os.environ.get("INFRAI_API_KEY"))
    result = process_avatar(
        AvatarUpload("tenant-acme", "acct-42", "profile.png", base64.b64encode(sample_png())), client
    )
    print({"tenant": result.tenant_id, "account": result.account_id, "image": result.image_id, "state": result.state})


if __name__ == "__main__":
    main()
