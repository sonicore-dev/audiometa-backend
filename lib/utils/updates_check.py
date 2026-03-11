import json
from fastapi import APIRouter, HTTPException
from dir_config import UPDATES_DATA_FILE

router = APIRouter()


def load_updates_data() -> dict:
    if not UPDATES_DATA_FILE.exists():
        return {}

    try:
        with open(UPDATES_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


@router.get("/check-update")
async def check_update():
    data = load_updates_data()

    version_name = data.get("version_name")
    version_code = data.get("version_code")
    force_update = data.get("force_update", False)

    if version_name is None or version_code is None:
        raise HTTPException(
            status_code=404,
            detail="Update info not available"
        )

    return {
        "version_name": str(version_name),
        "version_code": int(version_code),
        "force_update": bool(force_update)
    }