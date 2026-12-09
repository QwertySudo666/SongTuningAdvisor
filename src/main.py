from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from api import songs
from api import tunings
from errors.register_integrity_handlers import register_integrity_handlers

app = FastAPI()

register_integrity_handlers(app)

app.include_router(songs.router)
app.include_router(tunings.router)

origins = [
    "http://localhost:5173",  # Vite / React dev server
    "http://localhost:3000",
    "https://your-production-domain.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Hello World"}
