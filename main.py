import json
import subprocess
from pathlib import Path

from fastapi import FastAPI, Request, responses
from fastapi.templating import Jinja2Templates
import uvicorn
from fastapi.staticfiles import StaticFiles


# Initialize the FastAPI app
app = FastAPI(title="Event Landing Page")

# Mount the static directory to serve CSS and images
app.mount("/static", StaticFiles(directory="static"), name="static")

# Set up the template engine
templates = Jinja2Templates(directory="templates")

@app.get("/")
async def serve_homepage(request: Request):
    # Render the index.html template when visiting the root URL

    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/q")
async def qr_shortlink(request: Request):
    if request.url.query == "0":  # Verificatie zodat niet zomaar alle bezoeken aan /qr meetellen aan de scan teller. (https://studec27.org/qr?0)

        file_path = Path("stats.json")
        file_path.touch(exist_ok=True)  # Creates the file if missing; does nothing if it exists

        with file_path.open("r", encoding="utf-8") as f:
            try:
                stats: dict = json.load(f)
            except json.JSONDecodeError:
                print("`stats.json` was malformed, resetting.")
                stats = {}

        scans = stats.get("qr_scans", 0)
        stats["qr_scans"] = scans + 1
        with file_path.open("w", encoding="utf-8") as w:
            json.dump(obj=stats, fp=w)

    return responses.RedirectResponse(url="https://docs.google.com/forms/d/e/1FAIpQLSdMVul-aAQ8eJiUb4yb9OAXGAQebdNshhz3dji2O1fEpa-JlA/viewform?pli=1&pli=1&pli=1&pli=1")

@app.get("/dev/stats/")
async def get_stats():
    file_path = Path("stats.json")
    file_path.touch(exist_ok=True)  # Creates the file if missing; does nothing if it exists

    with file_path.open("r", encoding="utf-8") as f:
        try:
            stats: dict = json.load(f)
        except json.JSONDecodeError:
            print("`stats.json` was malformed, resetting.")
            stats = {}

    return stats


@app.get("/dev/fetch_reset")
async def match_github(request: Request):
  fetch = subprocess.run(
      ["git", "fetch", "origin", "master"], capture_output=True, text=True
  )
  reset = subprocess.run(
      ["git", "reset", "--hard", "origin/master"],
      capture_output=True,
      text=True,
  )
  return {
      "fetch_stdout": fetch.stdout,
      "fetch_stderr": fetch.stderr,
      "reset_stdout": reset.stdout,
      "reset_stderr": reset.stderr,
      "returncode": reset.returncode,
  }



if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=6522, reload=True)
    # uvicorn.run("main:app", host="0.0.0.0", port=6522, reload=True)
