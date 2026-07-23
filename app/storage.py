import logging
import uuid

import httpx
from fastapi import HTTPException

from app.config import settings

logger = logging.getLogger(__name__)

EXTENSIONS = {
    'image/png': 'png',
    'image/jpeg': 'jpg',
    'image/webp': 'webp',
}


def upload_image(file_bytes: bytes, content_type: str) -> str:
    extension = EXTENSIONS[content_type]
    path = f'{uuid.uuid4()}.{extension}'
    url = (
        f'{settings.supabase_url}/storage/v1/object/'
        f'{settings.supabase_storage_bucket}/{path}'
    )
    headers = {
        'apikey': settings.supabase_service_role_key,
        'Authorization': f'Bearer {settings.supabase_service_role_key}',
        'Content-Type': content_type,
    }
    response = httpx.post(url, headers=headers, content=file_bytes, timeout=30.0)
    if not response.is_success:
        raise HTTPException(status_code=502, detail='Failed to upload image')
    return (
        f'{settings.supabase_url}/storage/v1/object/public/'
        f'{settings.supabase_storage_bucket}/{path}'
    )


def delete_image(image_url: str) -> None:
    prefix = (
        f'{settings.supabase_url}/storage/v1/object/public/'
        f'{settings.supabase_storage_bucket}/'
    )
    if not image_url.startswith(prefix):
        logger.warning('想定外のimage_url形式のため削除をスキップ: %s', image_url)
        return

    path = image_url.removeprefix(prefix)
    url = (
        f'{settings.supabase_url}/storage/v1/object/'
        f'{settings.supabase_storage_bucket}/{path}'
    )
    headers = {
        'apikey': settings.supabase_service_role_key,
        'Authorization': f'Bearer {settings.supabase_service_role_key}',
    }
    response = httpx.delete(url, headers=headers, timeout=30.0)
    if not response.is_success:
        logger.warning(
            '画像の削除に失敗しました: %s (status=%s)', url, response.status_code
        )
