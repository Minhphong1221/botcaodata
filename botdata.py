from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telethon.sync import TelegramClient
from telethon.tl.functions.contacts import ImportContactsRequest, DeleteContactsRequest
from telethon.tl.types import InputPhoneContact

api_id =24344992
api_hash = '8f125b6b3cc2cf94f8da144b92bf7d9b'
session_name = 'user_session'
bot_token = '8382640439:AAF0j4-ZsSJtVFjpVEJnAOJNNRNm8yot574'

user_data = {}
telethon_client = TelegramClient(session_name, api_id, api_hash)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data[user_id] = {"step": "awaiting_numbers"}
    await update.message.reply_text("📥 Gửi danh sách số điện thoại (phân tách bằng dấu phẩy):")

async def handle_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    if user_id not in user_data:
        await update.message.reply_text("❗ Vui lòng bắt đầu bằng lệnh /start")
        return

    step = user_data[user_id].get("step")

    if step == "awaiting_numbers":
        numbers = [x.strip().replace("+", "") for x in text.split(",") if x.strip()]
        if not numbers:
            await update.message.reply_text("⚠️ Danh sách không hợp lệ. Gửi lại:")
            return
        user_data[user_id]["numbers"] = numbers
        user_data[user_id]["step"] = "awaiting_message"
        await update.message.reply_text("✍️ Gửi nội dung tin nhắn bạn muốn gửi:")

    elif step == "awaiting_message":
        user_data[user_id]["message"] = text
        await update.message.reply_text("⏳ Đang gửi tin nhắn...")
        await send_messages(update, context, user_data[user_id])
        del user_data[user_id]

async def send_messages(update: Update, context: ContextTypes.DEFAULT_TYPE, data):
    await telethon_client.start()
    numbers = data["numbers"]
    message = data["message"]

    contacts = [InputPhoneContact(client_id=i, phone=n, first_name="Temp", last_name="") for i, n in enumerate(numbers)]
    result = await telethon_client(ImportContactsRequest(contacts))
    users = result.users

    if not users:
        await update.message.reply_text("❌ Không tìm thấy tài khoản Telegram nào.")
        return

    success, failed = [], []
    for user in users:
        try:
            await telethon_client.send_message(user.id, message)
            success.append(user.phone or str(user.id))
        except:
            failed.append(user.phone or str(user.id))

    await telethon_client(DeleteContactsRequest(id=[user.id for user in users]))

    reply = f"✅ Đã gửi đến: {', '.join(success) if success else 'không ai'}"
    if failed:
        reply += f"\n❌ Gửi thất bại: {', '.join(failed)}"
    await update.message.reply_text(reply)

def main():
    app = ApplicationBuilder().token(bot_token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_input))
    app.run_polling()

if __name__ == "__main__":
    main()
