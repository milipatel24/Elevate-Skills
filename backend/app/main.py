from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import APP_NAME
from app.db.session import get_db
from fastapi.staticfiles import StaticFiles
import os
from app.api.v1 import auth
from app.api.v1 import students
from app.api.v1 import categories
from app.api.v1 import subcategories
from app.api.v1 import instructors
from app.api.v1 import admins
from app.api.v1 import course
from app.api.v1 import enrollments
from app.api.v1 import sections
from app.api.v1 import chat
from app.api.v1 import lessons
from app.api.v1 import lesson_content
from app.api.v1 import quiz
from app.api.v1 import quizzes
from app.api.v1 import certificates

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title=APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the exact domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("app/uploads/documents", exist_ok=True)
app.mount("/app/uploads", StaticFiles(directory="app/uploads"), name="uploads")


app.include_router(auth.router, prefix="/api/v1")
app.include_router(students.router, prefix="/api/v1")
app.include_router(categories.router, prefix="/api/v1")
app.include_router(subcategories.router, prefix="/api/v1")
app.include_router(instructors.router, prefix="/api/v1")
app.include_router(admins.router, prefix="/api/v1")
app.include_router(course.router, prefix="/api/v1")
app.include_router(enrollments.router, prefix="/api/v1")
app.include_router(sections.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(lessons.router, prefix="/api/v1")
app.include_router(lessons.learner_router, prefix="/api/v1")
app.include_router(lesson_content.router, prefix="/api/v1")
app.include_router(quiz.router, prefix="/api/v1")
app.include_router(quizzes.router, prefix="/api/v1")
app.include_router(certificates.router, prefix="/api/v1")


@app.get("/")
def root() -> dict[str, str]:
	return {
		"message": "Backend server is running"
	}


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)) -> dict[str, str]:
	try:
		await db.execute(text("SELECT 1"))
		db_status = "connected"
	except SQLAlchemyError:
		db_status = "not connected"

	return {
		"server_status": "running",
		"database_status": db_status
	}


if __name__ == "__main__":
	import uvicorn

	uvicorn.run(app, host="0.0.0.0", port=8000)
