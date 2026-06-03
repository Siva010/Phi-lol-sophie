from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List

app = FastAPI(
    title="Philosophers Arena API",
    description="Backend API for the Philosophers Arena AI web application",
    version="0.1.0",
)

# Configure CORS
origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Welcome to the Philosophers Arena API"}

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

# Simple Connection Manager for WebSockets
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

@app.websocket("/api/debates/{debate_id}/stream")
async def websocket_endpoint(websocket: WebSocket, debate_id: str):
    await manager.connect(websocket)
    try:
        from app.agents.graph import debate_graph
        from langchain_core.messages import HumanMessage
        
        while True:
            data = await websocket.receive_text()
            # In a real app, parse data to get topic, philosophers, format, etc.
            # For now, we mock the initial state start
            initial_state = {
                "messages": [HumanMessage(content=f"Let's discuss: {data}")],
                "topic": data,
                "debate_id": debate_id,
                "philosophers": ["socrates", "nietzsche"],
                "turn_count": 0,
                "max_turns": 3,
                "format": "one-on-one",
                "moderator_mode": "neutral"
            }
            
            # Stream the LangGraph execution
            async for output in debate_graph.astream(initial_state):
                for node_name, state_update in output.items():
                    if "messages" in state_update and state_update["messages"]:
                        last_msg = state_update["messages"][-1]
                        await manager.send_message(f"[{node_name}] {last_msg.name or 'Moderator'}: {last_msg.content}", websocket)
                    elif "next_speaker" in state_update:
                        await manager.send_message(f"[System] Next up: {state_update['next_speaker']}", websocket)
                        
    except WebSocketDisconnect:
        manager.disconnect(websocket)
