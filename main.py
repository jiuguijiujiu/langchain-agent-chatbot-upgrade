import fastapi
from router import agent

app = fastapi.FastAPI(title="Agent Chat API")
app.include_router(agent.router)