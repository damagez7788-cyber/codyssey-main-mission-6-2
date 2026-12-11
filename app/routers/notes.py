from fastapi import APIRouter,Depends,Form,Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from ..database import get_db
from ..web import page,csrf_check
from ..repositories import notes
from ..services import notes as service
router=APIRouter()
@router.get('/')
def home(request:Request):return page(request,'home.html')
@router.get('/notes')
def listing(request:Request,q:str='',db:Session=Depends(get_db)):return page(request,'list.html',{'notes':notes.list_notes(db,q),'q':q,'states':service.STATES})
@router.get('/notes/new')
def new(request:Request):return page(request,'form.html',{'values':{},'states':service.STATES,'action':'/notes'})
@router.post('/notes')
def create(request:Request,title:str=Form(''),content:str=Form(''),status:str=Form('learning'),csrf:str=Form(''),db:Session=Depends(get_db)):
    csrf_check(request,csrf)
    try:note=service.create(db,title,content,status)
    except ValueError as error:return page(request,'form.html',{'values':{'title':title,'content':content,'status':status},'states':service.STATES,'action':'/notes','error':str(error)},422)
    return RedirectResponse(f'/notes/{note.id}',status_code=303)
@router.get('/notes/{id:int}')
def detail(id:int,request:Request,db:Session=Depends(get_db)):return page(request,'detail.html',{'note':service.require(db,id),'states':service.STATES})
@router.get('/notes/{id:int}/edit')
def edit(id:int,request:Request,db:Session=Depends(get_db)):
    note=service.require(db,id);return page(request,'form.html',{'values':note,'states':service.STATES,'action':f'/notes/{id}','editing':True})
@router.post('/notes/{id:int}')
def update(id:int,request:Request,title:str=Form(''),content:str=Form(''),status:str=Form('learning'),csrf:str=Form(''),db:Session=Depends(get_db)):
    csrf_check(request,csrf)
    try:note=service.update(db,id,title,content,status)
    except ValueError as error:return page(request,'form.html',{'values':{'title':title,'content':content,'status':status},'states':service.STATES,'action':f'/notes/{id}','editing':True,'error':str(error)},422)
    return RedirectResponse(f'/notes/{note.id}',status_code=303)
@router.post('/notes/{id:int}/delete')
def delete(id:int,request:Request,csrf:str=Form(''),db:Session=Depends(get_db)):
    csrf_check(request,csrf);notes.delete(db,service.require(db,id));return RedirectResponse('/notes',status_code=303)
