from contextlib import asynccontextmanager
from fastapi import FastAPI,Request,HTTPException
from fastapi.exceptions import RequestValidationError
from .database import Base,engine
from . import models
from .routers.notes import router
from .web import page
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    yield
    engine.dispose()
app=FastAPI(title='학습 작업 노트',lifespan=lifespan)
app.include_router(router)
@app.exception_handler(HTTPException)
async def http_error(request:Request,error:HTTPException):return page(request,'error.html',{'message':str(error.detail)},error.status_code)
@app.exception_handler(RequestValidationError)
async def validation_error(request:Request,error):return page(request,'error.html',{'message':'입력 형식이 올바르지 않습니다. 목록이나 양식을 다시 확인해주세요.'},422)
