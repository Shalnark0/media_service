from fastapi import APIRouter, UploadFile, File
from services.media import save_file
from tasks import handle_media_task

router = APIRouter()

@router.post("/load")
async def load_mediafile(file: UploadFile = File(...)):
    file_path = await save_file(file)
    
    task = handle_media_task.delay(file_path)
    
    return {
        "status": "processing", 
        "task_id": task.id,
        "path": file_path
    }
