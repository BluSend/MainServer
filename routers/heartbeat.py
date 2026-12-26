# BluSend
#
# Under active Development NOT production ready


from fastapi import APIRouter, WebSocket

hbRouter = APIRouter()



@hbRouter.websocket("/ws")
async def hb_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        print(data)
        await websocket.send_text(f"Message text was: {data}")
