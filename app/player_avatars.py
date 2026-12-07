import base64
from binascii import Error as Base64Error
from hashlib import sha256
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError

AVATAR_MAX_INPUT_BYTES = 5 * 1024 * 1024
AVATAR_SIZE = (200, 200)
SUPPORTED_AVATAR_FORMATS = {"JPEG", "PNG", "WEBP"}
SUPPORTED_AVATAR_TYPES = {"image/jpeg", "image/png", "image/webp"}


def decode_avatar(avatar: str) -> tuple[str, bytes]:
    try:
        header, encoded = avatar.split(",", 1)
    except ValueError as error:
        raise ValueError("avatar must be a Base64 image data URI") from error
    metadata, separator, encoding = header.partition(";")
    media_type = metadata.removeprefix("data:")
    if (
        not metadata.startswith("data:")
        or separator != ";"
        or encoding.lower() != "base64"
        or media_type not in SUPPORTED_AVATAR_TYPES
    ):
        raise ValueError("avatar must be a PNG, JPEG, or WebP Base64 image")
    try:
        image_bytes = base64.b64decode(encoded, validate=True)
    except (Base64Error, ValueError) as error:
        raise ValueError("avatar contains invalid Base64 data") from error
    return media_type, image_bytes


def avatar_version(avatar: str) -> str:
    _, image_bytes = decode_avatar(avatar)
    return sha256(image_bytes).hexdigest()


def avatar_url(player_id: int, avatar: str | None) -> str | None:
    if avatar is None:
        return None
    return f"/api/players/{player_id}/avatar/{avatar_version(avatar)}"


def normalize_avatar(avatar: str | None) -> str | None:
    if avatar is None:
        return None
    _, image_bytes = decode_avatar(avatar)
    if not image_bytes:
        raise ValueError("avatar image cannot be empty")
    if len(image_bytes) > AVATAR_MAX_INPUT_BYTES:
        raise ValueError("avatar image must be 5 MB or smaller")

    try:
        with Image.open(BytesIO(image_bytes)) as source:
            if source.format not in SUPPORTED_AVATAR_FORMATS:
                raise ValueError("avatar must be a PNG, JPEG, or WebP image")
            source.load()
            normalized = ImageOps.fit(
                ImageOps.exif_transpose(source).convert("RGBA"),
                AVATAR_SIZE,
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5),
            )
    except UnidentifiedImageError as error:
        raise ValueError("avatar must be a valid PNG, JPEG, or WebP image") from error
    except (OSError, Image.DecompressionBombError) as error:
        raise ValueError("avatar image could not be processed") from error

    output = BytesIO()
    normalized.save(output, format="PNG", optimize=True)
    encoded_avatar = base64.b64encode(output.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded_avatar}"
