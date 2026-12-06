from contextlib import asynccontextmanager
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,EmailStr
from database import get_database,student_table


class CreateStudent(BaseModel):
    name:str
    age:int
    course:str
    department:str
    email:EmailStr
    level:int
    year:int

class UpdateStudent(BaseModel):
    name:str | None = None
    age:int | None = None
    gender:str | None = None
    cours:str | None = None
    department:str | None = None
    
@asynccontextmanager

async def lifespan(app:FastAPI):
    student_table()
    yield


app = FastAPI(title='Student API',
              description='Student Management System',
              version='1.0.0',
              lifespan=lifespan)

@app.get("/")
def root():
    return {'message':'student API is running!',
            'status':'active'}


@app.post("/create-student",status_code=201)
def create_student(student:CreateStudent):
    conn = get_database()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            """INSERT INTO students(name,age,course,department,email,level,year)VALUES(?,?,?,?,?,?,?)""",(student.name,student.age,student.course,student.department,student.email,student.level,student.year)
        )
        conn.commit()
        student_id = cursor.lastrowid
        return {'message':'student created successfully!',
                'student_id':student_id,
                'student':student.model_dump()}
    except Exception as error:
        conn.rollback()
        raise HTTPException(status_code=400,detail=str(error))
    finally:
        conn.close()


@app.get("/get-all-student")
def get_all_student():
    conn = get_database()
    cursor = conn.cursor(conn)
    
    try:
        cursor.execute("SELECT * FROM students")
        all_student = cursor.fetchall()
        return {'all-student':len(all_student),
                'student':[dict(student) for student in all_student]}
    finally:
        conn.close()


@app.get("/get-student-by-id/{student_id}")
def get_student_by_id(student_id:int):
    conn = get_database()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM students WHERE student_id = ?",(student_id,))
        student_by_id = cursor.fetchone()
        if student_by_id is None:
            raise HTTPException(status_code=400,detail='student not found!')
        return {'student_id':dict(student_by_id)}
    finally:
        conn.close()

@app.put("/update-student/{student_id}")
def update_student(student_id:int,student:CreateStudent):
    conn  = get_database()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM students WHERE student_id = ?",(student_id,))
        existing_student = cursor.fetchone()
        if existing_student is None:
            raise HTTPException(status_code=400,detail='student not exists!')
        cursor.execute("UPDATE students SET name = ?,age = ?,gender = ? course = ?, department = ?, email = ?, level = ?,year = ? WHERE student_id = ?",(student.name,student.age,student.gender,student.course,student.department,student.email,student_id))
        conn.commit()
        
        return {'message':'student updated successfully!',
                'student_id':student_id,
                'student':student.model_dump()}
    finally:
        conn.close()


@app.patch("/patch-student/{student_id}")
def patch_student(student_id:int,student:UpdateStudent):
    conn = get_database()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM students WHERE student_id = ?",(student_id,))
        existing_student = cursor.fetchone()
        if existing_student is None:
            raise HTTPException(status_code=400,detail='student not found!')
        update_data = student.model_dump(excluded_unset=True)
        if not update_data:
            raise HTTPException(status_code=400,detail="No fields provided for updated")
        columns = ", ".join(f"{column} = ?" for column in update_data)
        values = list(update_data.values())
        values.append(student_id)
        cursor.execute(
            f"""
            UPDATE students SET {columns} WHERE student_id = ?
            """,values
        )
        conn.commit()
        
        return {
            "message":"student updated successfully!",
            "student_id":student_id,
            "updated_field":update_data
        }
    finally:
        conn.close()
        

