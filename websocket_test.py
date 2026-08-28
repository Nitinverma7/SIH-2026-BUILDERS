import asyncio
import websockets


async def test():
    url = "ws://127.0.0.1:8000/ws/traffic"

    print("Connecting to:", url)

    try:
        async with websockets.connect(url) as websocket:
            print("CONNECTED")

            message = await websocket.recv()

            print("RECEIVED:")
            print(message)

    except Exception as e:
        print("FAILED:")
        print(type(e).__name__, e)


asyncio.run(test())