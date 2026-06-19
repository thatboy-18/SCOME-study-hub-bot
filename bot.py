#!/usr/bin/env python
"""
SCOME KNUST Study Hub - Telegram Bot
Deployed on Render.com
"""

import logging
import os
import asyncio
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Import your bot token and course data
from config import BOT_TOKEN
from resources import COURSES, CLASS_LEVELS

# ============ SETUP ============
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create a Flask app for Render's health check
flask_app = Flask(__name__)

# ============ KEYBOARD FUNCTIONS ============
def get_main_menu():
    keyboard = []
    row = []
    for level in CLASS_LEVELS:
        emoji = COURSES.get(level, {}).get("emoji", "📚")
        row.append(InlineKeyboardButton(f"{emoji} {level}", callback_data=f"class_{level}"))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("❓ Help", callback_data="help")])
    return InlineKeyboardMarkup(keyboard)

def get_courses_menu(class_level):
    courses = COURSES.get(class_level, {}).get("courses", {})
    keyboard = []
    for course_name, course_data in courses.items():
        emoji = course_data.get("emoji", "📚")
        button = InlineKeyboardButton(
            f"{emoji} {course_name}",
            callback_data=f"course_{class_level}_{course_name}"
        )
        keyboard.append([button])
    keyboard.append([InlineKeyboardButton("🔙 Back to Main Menu", callback_data="back_to_main")])
    return InlineKeyboardMarkup(keyboard)

def get_resources_menu(class_level, course_name):
    resources = COURSES.get(class_level, {}).get("courses", {}).get(course_name, {}).get("resources", {})
    keyboard = []
    for resource_name in resources.keys():
        button = InlineKeyboardButton(
            resource_name,
            callback_data=f"resource_{class_level}_{course_name}_{resource_name}"
        )
        keyboard.append([button])
    keyboard.append([InlineKeyboardButton("🔙 Back to Courses", callback_data=f"back_to_courses_{class_level}")])
    keyboard.append([InlineKeyboardButton("🏠 Main Menu", callback_data="back_to_main")])
    return InlineKeyboardMarkup(keyboard)

# ============ BOT COMMAND HANDLERS ============
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    first_name = user.first_name
    welcome_message = f"""
🎓 **Welcome to SCOME KNUST Study Hub!**

Hello {first_name}! 👋

Your one-stop platform for medical learning resources at KNUST.

**How to get started:**
Select your class level below to access courses and resources.

⬇️ **Choose your class:**
"""
    await update.message.reply_text(
        welcome_message,
        reply_markup=get_main_menu(),
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_message = """
❓ **How to use the SCOME Study Hub Bot**

1. Click **/start** to begin
2. Select your **class level** (HB1, HB2, or HB3)
3. Choose a **course** from the list
4. Click on any **resource** to access it

**Available Commands:**
/start - Start the bot
/help - Show this help message
/classes - Show all available classes

**Navigation Tips:**
• Use 🔙 buttons to go back
• Click 🏠 Main Menu to restart

For more help, contact SCOME KNUST.
"""
    await update.message.reply_text(help_message, parse_mode="Markdown")

async def classes_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 **Available Classes**\n\nSelect your class below:",
        reply_markup=get_main_menu(),
        parse_mode="Markdown"
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    logger.info(f"Button clicked: {data}")

    if data.startswith("class_"):
        class_level = data.replace("class_", "")
        class_name = COURSES.get(class_level, {}).get("name", class_level)
        emoji = COURSES.get(class_level, {}).get("emoji", "📚")
        await query.edit_message_text(
            f"{emoji} **{class_name}**\n\nSelect a course below:",
            reply_markup=get_courses_menu(class_level),
            parse_mode="Markdown"
        )
    elif data.startswith("course_"):
        parts = data.split("_", 2)
        class_level = parts[1]
        course_name = parts[2]
        course_data = COURSES.get(class_level, {}).get("courses", {}).get(course_name, {})
        emoji = course_data.get("emoji", "📚")
        await query.edit_message_text(
            f"{emoji} **{course_name}**\n\n📖 Available resources:",
            reply_markup=get_resources_menu(class_level, course_name),
            parse_mode="Markdown"
        )
    elif data.startswith("resource_"):
        parts = data.split("_", 3)
        class_level = parts[1]
        course_name = parts[2]
        resource_name = parts[3]
        resources = COURSES.get(class_level, {}).get("courses", {}).get(course_name, {}).get("resources", {})
        resource_link = resources.get(resource_name, "#")
        await query.edit_message_text(
            f"📎 **{resource_name}**\n\n🔗 **Link:** {resource_link}\n\nClick the link above to access the resource.",
            reply_markup=get_resources_menu(class_level, course_name),
            parse_mode="Markdown"
        )
    elif data == "back_to_main":
        await query.edit_message_text(
            "🏠 **Main Menu**\n\nSelect your class below:",
            reply_markup=get_main_menu(),
            parse_mode="Markdown"
        )
    elif data.startswith("back_to_courses_"):
        class_level = data.replace("back_to_courses_", "")
        class_name = COURSES.get(class_level, {}).get("name", class_level)
        emoji = COURSES.get(class_level, {}).get("emoji", "📚")
        await query.edit_message_text(
            f"{emoji} **{class_name}**\n\nSelect a course below:",
            reply_markup=get_courses_menu(class_level),
            parse_mode="Markdown"
        )
    elif data == "help":
        await query.edit_message_text(
            "❓ **Help**\n\n1. Click /start to begin\n2. Select your class\n3. Choose a course\n4. Access resources!\n\nFor more help, contact SCOME KNUST.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🏠 Main Menu", callback_data="back_to_main")]
            ]),
            parse_mode="Markdown"
        )

# ============ ERROR HANDLER ============
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.warning(f"Update {update} caused error {context.error}")

# ============ RUN THE BOT ============
async def run_bot():
    """Starts the Telegram bot"""
    try:
        # Create the application
        app = Application.builder().token(BOT_TOKEN).build()
        
        # Add handlers
        app.add_handler(CommandHandler("start", start_command))
        app.add_handler(CommandHandler("help", help_command))
        app.add_handler(CommandHandler("classes", classes_command))
        app.add_handler(CallbackQueryHandler(button_handler))
        app.add_error_handler(error_handler)
        
        logger.info("🚀 Telegram bot is starting...")
        
        # Start the bot
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        
        logger.info("✅ Telegram bot is running!")
        
        # Keep the bot running
        while True:
            await asyncio.sleep(3600)  # Sleep for 1 hour
            
    except Exception as e:
        logger.error(f"Error starting bot: {e}")

# ============ FLASK HEALTH CHECK ============
@flask_app.route('/')
@flask_app.route('/health')
def health_check():
    """Health check endpoint for Render"""
    return "Bot is running!", 200

# ============ MAIN ============
if __name__ == "__main__":
    # Get port from environment
    port = int(os.environ.get("PORT", 5000))
    
    # Create and start the event loop for the bot
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    # Start the bot in the background
    bot_task = loop.create_task(run_bot())
    
    # Start Flask in a separate thread
    import threading
    def run_flask():
        flask_app.run(host="0.0.0.0", port=port)
    
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    
    logger.info(f"🌐 Flask server running on port {port}")
    
    # Run the event loop forever
    try:
        loop.run_forever()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
