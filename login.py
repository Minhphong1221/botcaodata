from telethon.sync import TelegramClient

API_ID = 28933673
API_HASH = '14255481fb2f206b17e48af4151aeac0'

client = TelegramClient('user_session', API_ID, API_HASH)
client.start()
print("✅ Đăng nhập thành công!")
