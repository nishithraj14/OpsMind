from fastapi import APIRouter, Request
from core.utils.feedback import store_feedback

router = APIRouter()


@router.post("/feedback")
async def receive_feedback(request: Request):
    data = await request.json()

    store_feedback(
        data["alert"],
        data["decision"],
        data["success"]
    )

    return {"status": "feedback stored"}