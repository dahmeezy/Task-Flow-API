from fastapi import FastAPI, HTTPException,status
from pydantic import BaseModel
from datetime import datetime, timezone
import sqlite3

# Database
now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

def create_task_table():
     conn =sqlite3.connect("tasks.db")
     cur = conn.cursor()
     cur.execute(create_table_query)
     conn.commit()
     conn.close()

def seed_tasks_if_empty():
     conn = sqlite3.connect("tasks.db")
     cur = conn.cursor()
     cur.execute("SELECT COUNT(*) FROM tasks")
     count = cur.fetchone()[0]
     if count == 0:
          sql ="INSERT INTO tasks (id, title, done, created_at, updated_at) VALUES (:id, :title, :done,:created_at, :updated_at)"
          cur.executemany(sql,SEED_TASKS)
     
     conn.commit()
     conn.close()

def clear_task():
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks")
    conn.commit()
    conn.close()

def get_all_tasks():
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    cur.execute("SELECT id, title, done, created_at, updated_at FROM tasks ORDER BY title COLLATE NOCASE")
    columns = cur.fetchall()
    conn.close()

    tasks =[]

    for column in columns:
         tasks.append({"id":column[0], "title":column[1], "done":bool(column[2]), "created_at":column[3], "updated_at":column[4]})
    return tasks


def get_one_task(id:int):
     conn = sqlite3.connect("tasks.db")
     cur = conn.cursor()
     cur.execute("SELECT id, title,done, created_at, updated_at FROM tasks WHERE id=?",(id,))
     column = cur.fetchone()
     conn.close()

     if column is None:
          return None         
     return {"id":column[0], "title":column[1],"done":bool(column[2]), "created_at": column[3], "updated_at": column[4] }


def add_task(title:str):
     conn =sqlite3.connect("tasks.db")
     cur = conn.cursor()
     cur.execute("INSERT INTO tasks (title, done) VALUES (?,?)",(title,False))
     lastId=cur.lastrowid
     conn.commit()
     conn.close()
     return get_one_task(lastId)

    #  return {"id":lastId,"title":title, "done":False, "created_at":now, "updated_at":now }

def update_task(id:int,title:str, done:bool):
     conn=sqlite3.connect("tasks.db")
     cur =conn.cursor()
     cur.execute("UPDATE tasks SET title = ?, done = ?, updated_at=CURRENT_TIMESTAMP WHERE id = ? ", (title,done, id))
     conn.commit()
     conn.close()

def delete_task(id:int):
     conn = sqlite3.connect("tasks.db")
     cur = conn.cursor()
     cur.execute("DELETE FROM tasks WHERE id = ?",(id,))
     conn.commit()
     conn.close()



def search_task(search=None, done=None):
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    conditions = []
    values = []

    if done is not None:
        conditions.append("done = ?")
        values.append(done) 

    if search is not None:
        conditions.append("title LIKE ?")
        values.append(f"%{search}%")

    sql = "SELECT id, title,done, created_at, updated_at FROM tasks"
    if conditions:    
        sql += " WHERE " + " AND ".join(conditions)
    sql+=" ORDER BY title COLLATE NOCASE"

    cur.execute(sql, values)
    res = cur.fetchall()
    conn.close()

    tasks =[]

    for r in res:
        tasks.append({"id":r[0],"title":r[1], "done":bool(r[2]), "created_at": r[3], "updated_at": r[4]})
    return tasks

def search_done(done:bool):
    dn = int(done)
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    cur.execute("SELECT id,title,done, created_at, updated_at  FROM tasks WHERE done = ?",(dn,))
    res = cur.fetchall()
    conn.close()

    tasks =[]

    for r in res:
        tasks.append({"id":r[0],"title":r[1], "done":bool(r[2]), "created_at": r[3], "updated_at": r[4]})
    return tasks

def count_total():
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM tasks")
    count = cur.fetchone()[0]
    conn.close()
    return count


def count_done():
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM tasks WHERE done = 1")
    count = cur.fetchone()[0]
    conn.close()
    return count

# create table
create_table_query ="""
CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    done BOOLEAN,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP) """

app = FastAPI(
    version="1.0.0",
    title="Task flow",
    description="Crud operations"
)

SEED_TASKS = [
     {
        "id": 1,
        "title": "Exercise",
        "done": True,
        "created_at":now,
        "updated_at":now
    },
    {
        "id": 2,
        "title": "Build a CRUD API",
        "done": True,
        "created_at":now,
        "updated_at":now
    },
    
    {
        "id": 3,
        "title": "Read 'Let's go' by Alex Edward",
        "done": False,
        "created_at":now,
        "updated_at":now
    }
]



class TaskCreate(BaseModel):
    title: str | None=None

class TaskUpdate(BaseModel):
     title:str | None = None
     done:bool | None = None
    

create_task_table()
seed_tasks_if_empty()

@app.get("/", summary="Describes my API.")
def root():
    return {"name": "Task API", "version":"1.0", "endpoints":["/tasks"]}

@app.get("/health", summary="Checks that server.")
def health():
    return {"status":"ok"}

@app.get("/tasks",summary="Displays all recorded tasks.")
def task(done: bool | None = None, search: str | None = None):
    
    return search_task(search, done)

    

@app.post("/tasks", status_code=status.HTTP_201_CREATED,summary="Creates a new task.")
def newTask(body:TaskCreate):

    # user has to enter task title
    if body.title is None or not body.title.strip():
        raise HTTPException(
                   status_code=status.HTTP_400_BAD_REQUEST,
                   detail={"error": "task has no title!"}
               )

    tasks=add_task(body.title)

    return tasks

@app.get("/tasks/{id}", summary="Displays a task with the specified ID.")
def oneTask(id:int):
    tasks=get_one_task(id)
    
    if tasks is None:
       raise HTTPException(
           status_code=status.HTTP_404_NOT_FOUND,
           detail={"error": f"Task {id} not found"}
       )
    return tasks

@app.put("/tasks/{id}", summary="Updates a task.") 
def updateTask(id:int, body:TaskUpdate):

    task = get_one_task(id)

    if task is None:
           raise HTTPException(
               status_code=status.HTTP_404_NOT_FOUND,
               detail={"error": f"Task {id} not found"}
           )

    if body.title is None and body.done is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": f"Send a title update or status update for task {id}"}
        )

    if body.title is not None and not body.title.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "title cannot be empty"}
        )
    
    if body.title is not None:
         task["title"]=body.title

    if body.done is not None:
        task["done"] = body.done
        
    
         
    # save_tasks(tasks)
    update_task(id,task["title"], task["done"])
    return get_one_task(id)

@app.delete("/tasks/{id}", status_code=status.HTTP_204_NO_CONTENT, summary="Deletes a task.")
def deleteTask(id:int):
    task = get_one_task(id)
    if task is None:
               raise HTTPException(
                   status_code=status.HTTP_404_NOT_FOUND,
                   detail={"error": f"Task {id} not found"}
               )
    
    delete_task(id)
    return

@app.get("/stats", summary="Gives a stat of the total number of tasks, pending one and completed ones.")
def stat():
     total=count_total()
     done =count_done()
     pending = total-done
     return {"total":total,
             "done":done,
             "open":pending}

@app.post("/reset", summary="Restores the seed tasks.")
def reset():
    clear_task()
    seed_tasks_if_empty()
    return get_all_tasks()