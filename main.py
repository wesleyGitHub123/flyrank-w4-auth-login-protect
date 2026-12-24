import fastapi, repository
from fastapi.responses import JSONResponse, Response
from fastapi import Header
from pydantic import BaseModel
from auth_client import get_auth_client
from supabase_auth.errors import AuthApiError

class NewTask(BaseModel):
    title: str | None = None
    description: str | None = None
    
class TaskUpdate(BaseModel):
    done: bool | None = None
    title: str | None = None

class Credentials(BaseModel):
    email: str | None = None
    password: str | None = None

repository.init_db()
supabase = get_auth_client()
print("Supabase client initialized")


app = fastapi.FastAPI()


    
@app.get("/", summary="Server name and version")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}

@app.get("/health",summary="Check health")
def read_health():
    return {"status": "ok"}

@app.get("/tasks", summary="List all tasks")
def get_tasks():
    return repository.get_all_tasks()


@app.get("/tasks/{id}", summary="Get one task by id")
def get_task(id: int):
    row = repository.get_task(id)
    if row is None:
        return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})
    return row

@app.get("/public/info")
def get_public_info():
    return {"message": "Welcome stranger! This info is public."}

@app.get("/protected/profile")
def get_protected_profile(authorization: str | None = Header(default=None)):
    if not authorization:
        return JSONResponse(status_code=401, content={"error": "Access token required"})
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return JSONResponse(status_code=401, content={"error": "Access token required"})
    token = parts[1]
    client = get_auth_client()
    try:
        response = client.auth.get_user(token)
    except AuthApiError as exc:
        if exc.code == "bad_jwt":
            return JSONResponse(status_code=401, content={"error": "Invalid or expired token"})
        raise
    return {"id": response.user.id, "email": response.user.email, "created_at": response.user.created_at}

@app.post("/tasks", status_code=201, summary="Create a task")
def create_task(task: NewTask):
    if not task.title or not task.title.strip():
        return JSONResponse(status_code=400, content={"error": "Please add a valid title"})
    return repository.create_task(task.title, task.description)

@app.post("/auth/signup", status_code=201)
def auth_signup(creden: Credentials):
    if not creden.email or not creden.password:
        return JSONResponse(status_code=400, content={"error": "empty email/password"})
    client = get_auth_client()
    response = client.auth.sign_up({
        "email": creden.email,
        "password":  creden.password
    })
    return response.user

@app.post("/auth/login")
def auth_login(creden: Credentials):
    if not creden.email or not creden.password:
            return JSONResponse(status_code=400, content={"error": "empty email/password"})
    client = get_auth_client()
    try:
        response = client.auth.sign_in_with_password({
            "email": creden.email,
            "password":  creden.password
        })
    except AuthApiError as exc:
        if exc.code == "invalid_credentials":
            return JSONResponse(status_code=401, content={"error": "Invalid login credentials"})
        raise
    return {"access_token": response.session.access_token, "refresh_token": response.session.refresh_token}



@app.put("/tasks/{id}", summary="Update a task's title and/or done")
def update_task(id: int, task_update:TaskUpdate):
    if (task_update.title is None and task_update.done is None) or (task_update.title is not  None and not task_update.title.strip()):
        return JSONResponse(status_code=400, content = {"error": "Task isn't valid"})

    row = repository.update_task(id, task_update.title, task_update.done)

    if row is None:
        return JSONResponse(status_code=404, content = {"error": "Id isn't valid"}) 
    return row

@app.delete("/tasks/{id}", status_code=204, summary="Delete a task")
def delete_task(id: int):
    row = repository.delete_task(id)
    if row is None:
        return JSONResponse(status_code=404, content={"error": "Id isn't valid"})
    return Response(status_code=204)