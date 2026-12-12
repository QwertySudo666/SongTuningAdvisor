from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from api import auth, recommendations, songs, tunings
from errors.handlers import register_error_handlers

app = FastAPI()

register_error_handlers(app)

app.include_router(auth.router)
app.include_router(recommendations.router)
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
