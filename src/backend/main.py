import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from .database import Base, engine
from .routers import auth, users, labs, reservations
from .exceptions import not_found, forbidden, conflict, bad_request, unauthorized
from fastapi import Request
from fastapi.responses import JSONResponse

app = FastAPI(title="机房预约系统", version="0.1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户管理"])
app.include_router(labs.router, prefix="/api/labs", tags=["机房管理"])
app.include_router(reservations.router, prefix="/api/reservations", tags=["预约管理"])

# Mount static files for web frontend
app.mount("/static", StaticFiles(directory="src/frontend_web"), name="static")


@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")



@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    uvicorn.run("src.backend.main:app", host="0.0.0.0", port=8000, reload=True)
