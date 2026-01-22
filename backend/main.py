from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CalculationRequest(BaseModel):
    expression: str

class CalculationResponse(BaseModel):
    result: str
    is_error: bool

def is_check_expression_valid(expression: str) -> bool:
    """Checks if the expression contains only allowed characters."""
    allowed = set("0123456789+-*/.() ")
    return all(c in allowed for c in expression)

def calculate_expression(expression: str):
    """Calculates the result of the expression."""
    try:
        if not is_check_expression_valid(expression):
             return "Invalid Input", True
        # eval is used for simplicity (KISS), but restricted scope
        result = eval(expression, {"__builtins__": None}, {})
        return str(result), False
    except Exception as e:
        return "Error", True

@app.post("/api/calculate", response_model=CalculationResponse)
def get_calculation_result(data: CalculationRequest):
    result, is_error = calculate_expression(data.expression)
    return CalculationResponse(result=result, is_error=is_error)

# Mount static files
# We mount the frontend directory to serve index.html
if os.path.exists("../frontend"):
    app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
elif os.path.exists("frontend"): # If running from root
    app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
