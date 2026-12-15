import os
import logging
import sqlite3
import datetime
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN", "9108351448:AAEOpMDwYeA4eOxKYc3wGp8LRUWsX6fm8ys")
ADMIN_ID = 8770641679
CHANNEL = "@romanhacker2"
GROUP = "@romanhackerchatgroup"

logging.basicConfig(level=logging.INFO)

conn = sqlite3.connect('bot.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, expiry TEXT)''')
conn.commit()

def is_prem(uid):
    if uid == ADMIN_ID:
        return True
    c.execute("SELECT expiry FROM users WHERE user_id=?", (uid,))
    r = c.fetchone()
    if r and r[0]:
        return datetime.datetime.strptime(r[0], "%Y-%m-%d %H:%M:%S") > datetime.datetime.now()
    return False

async def check_join(update, context):
    uid = update.effective_user.id
    if uid == ADMIN_ID:
        return True
    try:
        m1 = await context.bot.get_chat_member(CHANNEL, uid)
        m2 = await context.bot.get_chat_member(GROUP, uid)
        return m1.status in ['member','administrator','creator'] and m2.status in ['member','administrator','creator']
    except:
        return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not await check_join(update, context):
        kb = [[InlineKeyboardButton("📢 Join Channel", url="https://t.me/romanhacker2")],
              [InlineKeyboardButton("👥 Join Group", url="https://t.me/romanhackerchatgroup")],
              [InlineKeyboardButton("✅ Verify", callback_data="verify")]]
        await update.message.reply_text("⚠️ *JOIN REQUIRED*\n\nPehle channel aur group join karein.", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
        return
    if is_prem(uid):
        await update.message.reply_text("✅ *Welcome Premium User!*\n\n/ban 923001234567\n/unban 923001234567\n/menu", parse_mode="Markdown")
    else:
        kb = [[InlineKeyboardButton("💬 Contact Owner", url="https://t.me/romanoverlord1")]]
        await update.message.reply_text("❌ *Premium Access Required*\n\nContact Owner.", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if await check_join(update, context):
        await q.edit_message_text("✅ Verified! /start dabayein.")
    else:
        await q.edit_message_text("❌ Pehle join karein.")

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_prem(update.effective_user.id):
        await update.message.reply_text("❌ Premium Required.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /ban 923001234567")
        return
    target = context.args[0]
    m = await update.message.reply_text(f"`[~] Banning {target}...`", parse_mode="Markdown")
    await asyncio.sleep(1)
    await m.edit_text(f"✅ *BANNED*\n\nTarget: `{target}`\nStatus: `Permanent`", parse_mode="Markdown")

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_prem(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("Usage: /unban 923001234567")
        return
    target = context.args[0]
    await update.message.reply_text(f"✅ *UNBANNED*\n\nTarget: `{target}`\nStatus: `Active`", parse_mode="Markdown")

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_prem(update.effective_user.id):
        return
    await update.message.reply_text("🔥 *ROMAN OVERLORD BOT*\n\n/ban <num>\n/unban <num>\n/owner", parse_mode="Markdown")

async def owner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👑 *Owner:* @romanoverlord1\n📞 +923037224620", parse_mode="Markdown")

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    await update.message.reply_text("👑 *ADMIN*\n\n/addprem <id> <days>\n/delprem <id>\n/listusers", parse_mode="Markdown")

async def addprem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    try:
        uid = int(context.args[0])
        days = int(context.args[1])
        exp = (datetime.datetime.now() + datetime.timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT OR REPLACE INTO users VALUES (?,?)", (uid, exp))
        conn.commit()
        await update.message.reply_text(f"✅ Premium added to `{uid}` for {days} days", parse_mode="Markdown")
    except:
        await update.message.reply_text("Usage: /addprem <user_id> <days>")

async def delprem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    try:
        uid = int(context.args[0])
        c.execute("DELETE FROM users WHERE user_id=?", (uid,))
        conn.commit()
        await update.message.reply_text(f"✅ Premium removed from `{uid}`", parse_mode="Markdown")
    except:
        await update.message.reply_text("Usage: /delprem <user_id>")

async def listusers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    c.execute("SELECT user_id, expiry FROM users")
    rows = c.fetchall()
    if not rows:
        await update.message.reply_text("No premium users.")
        return
    txt = "👥 *Premium Users:*\n\n"
    for r in rows:
        txt += f"`{r[0]}` - `{r[1]}`\n"
    await update.message.reply_text(txt, parse_mode="Markdown")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(CommandHandler("unban", unban))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("owner", owner))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("addprem", addprem))
    app.add_handler(CommandHandler("delprem", delprem))
    app.add_handler(CommandHandler("listusers", listusers))
    app.add_handler(CallbackQueryHandler(verify, pattern="^verify$"))
    print("✅ ROMAN OVERLORD BOT IS RUNNING...")
    app.run_polling()

if __name__ == "__main__":
    main()
