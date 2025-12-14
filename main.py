import os
import asyncio
import requests
from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.sessions import StringSession

# Load .env
load_dotenv()

# Telegram config
api_id = int(os.getenv("TG_API_ID"))
api_hash = os.getenv("TG_API_HASH")
session_str = os.getenv("TG_SESSION")
target_group = os.getenv("TG_GROUP")

# Facebook config
fb_page_id = os.getenv("FB_PAGE_ID")
fb_access_token = os.getenv("FB_ACCESS_TOKEN")

# Telegram client
client = TelegramClient(
    StringSession(session_str),
    api_id,
    api_hash
)

async def main():
    await client.start()
    print("✅ Telegram client started")
    print("👀 Monitoring Telegram group...")

    @client.on(events.NewMessage(chats=target_group))
    async def handler(event):
        caption = event.text or ""

        # -------- PHOTO --------
        if event.photo:
            print("📸 New photo detected")
            file_path = await event.download_media()

            with open(file_path, "rb") as f:
                r = requests.post(
                    f"https://graph.facebook.com/{fb_page_id}/photos",
                    files={"source": f},
                    data={
                        "access_token": fb_access_token,
                        "caption": caption
                    }
                )

            if r.ok:
                print("✅ Photo uploaded to Facebook")
            else:
                print("❌ Facebook photo error:", r.text)

            os.remove(file_path)

        # -------- VIDEO --------
        elif event.video:
            print("🎥 New video detected")
            file_path = await event.download_media()

            with open(file_path, "rb") as f:
                r = requests.post(
                    f"https://graph.facebook.com/{fb_page_id}/videos",
                    files={"source": f},
                    data={
                        "access_token": fb_access_token,
                        "description": caption
                    }
                )

            if r.ok:
                print("✅ Video uploaded to Facebook")
            else:
                print("❌ Facebook video error:", r.text)

            os.remove(file_path)

    await client.run_until_disconnected()

asyncio.run(main())
