"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

import os
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.shared.activities_data import activities

app = FastAPI(
    title="Mergington High School API",
    description="API for viewing and signing up for extracurricular activities",
)

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount(
    "/static",
    StaticFiles(directory=os.path.join(current_dir, "static")),
    name="static",
)


class StudentRequest(BaseModel):
    student: str


def get_activities() -> dict:
    return activities


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities_endpoint(activities: dict = Depends(get_activities)):
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(
    activity_name: str,
    req: StudentRequest,
    activities: dict = Depends(get_activities),
):
    """Sign up a student for an activity"""
    activity = activities.get(activity_name)
    if activity is None:
        raise HTTPException(status_code=404, detail="Activity not found")

    email = req.student
    if email in activity["participants"]:
        raise HTTPException(status_code=400, detail="Student already signed up for this activity")

    if len(activity["participants"]) >= activity["max_participants"]:
        raise HTTPException(status_code=400, detail="Activity is full")

    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.post("/activities/{activity_name}/unregister")
def unregister_from_activity(
    activity_name: str,
    req: StudentRequest,
    activities: dict = Depends(get_activities),
):
    """Remove a student from an activity"""
    activity = activities.get(activity_name)
    if activity is None:
        raise HTTPException(status_code=404, detail="Activity not found")

    email = req.student
    try:
        activity["participants"].remove(email)
    except ValueError:
        raise HTTPException(status_code=400, detail="Student not registered for this activity")

    return {"message": f"Removed {email} from {activity_name}"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False,
    )
