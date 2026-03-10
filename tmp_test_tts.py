import asyncio
import edge_tts

async def test():
    communicate = edge_tts.Communicate("Hello world", "en-US-GuyNeural")
    async for chunk in communicate.stream():
        print(f"Type: {chunk['type']}")
        if chunk['type'] == 'WordBoundary':
            print(f"Data: {chunk}")

if __name__ == "__main__":
    asyncio.run(test())
