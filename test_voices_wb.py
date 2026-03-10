import asyncio
import edge_tts

async def test_voices():
    voices = ["en-US-AriaNeural", "en-GB-SoniaNeural", "en-US-ChristopherNeural"]
    for v in voices:
        print(f"\nTesting voice: {v}")
        communicate = edge_tts.Communicate("The quick brown fox jumps over the lazy dog", v)
        async for chunk in communicate.stream():
            if chunk['type'] == 'WordBoundary':
                print(f"Found WordBoundary for {v}: {chunk['text']} at {chunk['offset']}")
                break
        else:
            print(f"No WordBoundary found for {v}")

if __name__ == "__main__":
    asyncio.run(test_voices())
