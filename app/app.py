from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.development.basic import basic
import time



# tags
tags_metadata = [
    {
        "name": "Basic",
        "description": "Tra soát giao dịch",
    },
]

app = FastAPI(
    title="Basic",
    description="API for basic operations",
    version="1.0.0",
    openapi_tags=tags_metadata,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins, adjust as needed
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods, adjust as needed
    allow_headers=["*"],  # Allows all headers, adjust as needed
)   

app.include_router(basic, prefix="/basic", tags=["Basic"])

@app.on_event("startup")
async def startup_event():
    """
    Startup event to initialize resources if needed.
    """
    start = time.perf_counter()
    print("Starting up the application...")
    
    end = time.perf_counter()
    print(f"Application started in {end - start:.2f} seconds.")
    # Here you can add any startup logic, like connecting to a database
    print("Application startup: initializing resources...")

