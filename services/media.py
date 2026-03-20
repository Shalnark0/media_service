import shutil
from pathlib import Path
from fastapi.concurrency import run_in_threadpool
from fastapi import UploadFile
import ffmpeg
from PIL import Image
import os

UPLOAD_DIR = Path("temp_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

async def save_file(file: UploadFile) -> str:
    file_path = UPLOAD_DIR / f"temp_{file.filename}"
    
    # Выносим блокирующую запись файла в threadpool
    def sync_save():
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    
    await run_in_threadpool(sync_save)
    return str(file_path)


async def process_mediafiles(file_path: str):
    ext = os.path.splitext(file_path)[1].lower()
    output_path = f"compressed_{os.path.basename(file_path)}"
    
    if ext in ['.jpg', '.jpeg', '.png']:
        # Запускаем сжатие фото в пуле потоков
        return await run_in_threadpool(compress_image, file_path, output_path)
    
    elif ext in ['.mp4', '.mov', '.avi', '.mkv']:
        # Запускаем сжатие видео в пуле потоков
        return await run_in_threadpool(compress_video, file_path, output_path)
    
    return "Unsupported format"

def compress_image(input_path: str, output_path: str, quality: int = 70):
    """Синхронное сжатие изображения"""
    with Image.open(input_path) as img:
        # Конвертируем в RGB (на случай RGBA/PNG для сохранения в JPEG)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(output_path, "JPEG", optimize=True, quality=quality)
    return output_path

def compress_video(input_path: str, output_path: str):
    """Синхронное сжатие видео через FFmpeg"""
    try:
        (
            ffmpeg
            .input(input_path)
            .output(output_path, vcodec='libx264', crf=28, preset='fast') 
            # crf 28 — хороший баланс сжатия и качества (выше = меньше размер)
            .overwrite_output()
            .run(quiet=True)
        )
        return output_path
    except ffmpeg.Error as e:
        return f"Error: {e}"

    
