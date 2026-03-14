import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from agent import ComputerUseAgent
from browser import PlaywrightComputer

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


class RunRequest(BaseModel):
    task: str
    initial_url: Optional[str] = None


class RunResponse(BaseModel):
    success: bool
    message: str


app = FastAPI(title="Computer Use Web")


@app.get("/")
async def serve_ui():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if not os.path.isfile(index_path):
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index_path)


@app.post("/run", response_model=RunResponse)
def run_agent(request: RunRequest):
    if not request.task or not request.task.strip():
        raise HTTPException(status_code=400, detail="task is required")

    if not os.environ.get("GOOGLE_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="GOOGLE_API_KEY environment variable is not set",
        )

    try:
        initial_url = request.initial_url or "https://www.google.com"
        computer = PlaywrightComputer(initial_url=initial_url)
        agent = ComputerUseAgent(computer)
        agent.run(goal=request.task.strip(), max_steps=20)
        return RunResponse(success=True, message="Task completed.")
    except Exception as e:
        err = str(e)
        if "429" in err or "RESOURCE_EXHAUSTED" in err or "quota" in err.lower():
            message = (
                "Quota/rate limit exceeded. Wait a minute and try again, or check your plan and billing: "
                "https://ai.google.dev/gemini-api/docs/rate-limits"
            )
        else:
            message = err
        return RunResponse(success=False, message=message)
    # Browser is left open on purpose (no computer.close())


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
