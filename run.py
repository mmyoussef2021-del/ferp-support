"""نقطة تشغيل على Render: uvicorn بيسمع على البورت اللي Render بيحدده في PORT."""
import os

import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("PORT", "10000"))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, workers=1, log_level="info")
