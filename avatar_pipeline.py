from __future__ import annotations

from dataclasses import dataclass

from infrai_client import ImageRef, InfraiClient


@dataclass(frozen=True)
class AvatarUpload:
    tenant_id: str
    account_id: str
    filename: str
    content: bytes


@dataclass(frozen=True)
class AvatarResult:
    tenant_id: str
    account_id: str
    image_id: str
    state: str


def process_avatar(upload: AvatarUpload, client: InfraiClient) -> AvatarResult:
    """Run the onboarding avatar transition and return the account-facing state."""
    original = client.upload(upload.content, upload.filename)
    cropped = client.smart_crop(original, "1:1")
    optimized = client.compress(cropped, "webp")
    return AvatarResult(upload.tenant_id, upload.account_id, optimized.id, "avatar_ready")


def avatar_state_for(role: str, has_image: bool) -> str:
    if role == "admin" and not has_image:
        return "avatar_required"
    return "avatar_ready" if has_image else "avatar_pending"
