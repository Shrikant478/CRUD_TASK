import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE = "db.sqlite3"

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''CREATE TABLE IF NOT EXISTS company (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        location TEXT NOT NULL
                    )''')
    conn.commit()
    conn.close()

init_db()

class CompanyCreate(BaseModel):
    name: str
    location: str

class CompanyResponse(BaseModel):
    id: int
    name: str
    location: str

@app.post("/companies/", response_model=CompanyResponse)
def create_company(company: CompanyCreate):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM company WHERE name = ?", (company.name,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Company with this name already exists")
    cursor.execute("INSERT INTO company (name, location) VALUES (?, ?)", (company.name, company.location))
    conn.commit()
    company_id = cursor.lastrowid
    conn.close()
    return CompanyResponse(id=company_id, name=company.name, location=company.location)

@app.get("/companies/", response_model=list[CompanyResponse])
def read_companies(skip: int = 0, limit: int = 100):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, location FROM company LIMIT ? OFFSET ?", (limit, skip))
    rows = cursor.fetchall()
    conn.close()
    return [CompanyResponse(id=row['id'], name=row['name'], location=row['location']) for row in rows]

@app.get("/companies/{company_id}", response_model=CompanyResponse)
def read_company(company_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, location FROM company WHERE id = ?", (company_id,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return CompanyResponse(id=row['id'], name=row['name'], location=row['location'])

@app.put("/companies/{company_id}", response_model=CompanyResponse)
def update_company(company_id: int, company: CompanyCreate):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE company SET name = ?, location = ? WHERE id = ?", (company.name, company.location, company_id))
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Company not found")
    conn.commit()
    conn.close()
    return CompanyResponse(id=company_id, name=company.name, location=company.location)

@app.delete("/companies/{company_id}")
def delete_company(company_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM company WHERE id = ?", (company_id,))
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Company not found")
    conn.commit()
    conn.close()
    return {"message": "Company deleted"}
