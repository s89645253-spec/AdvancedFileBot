# bot.py

from pyrogram import Client, filters
from pymongo import MongoClient
from config import *

# --- MongoDB setup ---
mongo_client = MongoClient(MONGO_URI)
db = mongo_client[DATABASE_NAME]
files_col = db[COLLECTION_NAME]

# --- Bot setup ---
app = Client(
    "FileStoreBot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# --- Start command ---
@app.on_message(filters.command("start"))
async def start(client, message):
    if len(message.command) == 2:
        code = message.command[1]
        data = files_col.find_one({"code": code})

        if not data:
            return await message.reply("❌ File not found")

        await client.copy_message(
            chat_id=message.chat.id,
            from_chat_id=CHANNEL_ID,
            message_id=data["msg_id"]
        )
    else:
        await message.reply("👋 Send me a file to get a permanent link.")

# --- File handler (admin only) ---
@app.on_message(filters.private & filters.user(OWNER_ID) & filters.document)
async def save_file(client, message):
    sent = await message.copy(CHANNEL_ID)

    code = str(sent.id)

    files_col.insert_one({
        "code": code,
        "msg_id": sent.id,
        "file_name": message.document.file_name,
        "file_size": message.document.file_size
    })

    link = f"https://t.me/{(await client.get_me()).username}?start={code}"

    await message.reply(
        f"✅ File Saved\n\n"
        f"📄 {message.document.file_name}\n"
        f"🔗 Permanent Link:\n{link}"
    )

# --- Run bot ---
print("🤖 Bot is running...")
app.run()