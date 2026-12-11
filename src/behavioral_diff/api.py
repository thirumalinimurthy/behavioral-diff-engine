
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .scenario_runner import ScenarioRunner


app = FastAPI(
    title="Behavioral Diff Engine API",
    description="Compare program behavior across trusted scenarios.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

runner = ScenarioRunner()


class ScenarioRequest(BaseModel):
    input_value: float = Field(
        ...,
        description="Numeric input for the selected scenario."
    )


@app.get("/")
def home():
    return {
        "status": "online",
        "message": "Behavioral Diff Engine API is running."
    }


@app.get("/api/scenarios")
def get_scenarios():
    return {
        "scenarios": runner.list_scenarios()
    }


@app.post("/api/scenarios/{scenario_id}/run")
def run_scenario(scenario_id: str, request: ScenarioRequest):

    try:
        return runner.run(
            scenario_id,
            request.input_value
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
