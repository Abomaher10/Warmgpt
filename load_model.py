import logging
import torch
import numpy as np
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# إعداد السجلات
logging.basicConfig(
 format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
 level=logging.INFO
)
logger = logging.getLogger(__name__)

# 1. تحميل النموذج
def load_model():
 """
 تحميل النموذج والموديلات.
 """
 try:
 # محاولة تحميل المعاملات (Arguments) الخاصة بالنموذج
 args = torch.load('models/model_args.pt')
 
 # إنشاء النموذج
 model = args.model_cls(**args.model_kwargs)
 
 # تحميل أوزان النموذج
 state_dict = torch.load('models/model_state_dict.pt')
 model.load_state_dict(state_dict)
 
 # وضع النموذج في وضع التقييم
 model.eval()
 
 logger.info("Model loaded successfully.")
 return model, args
 except Exception as e:
 logger.error(f"Failed to load model: {e}")
 logger.info("Attempting to load from GitHub repository structure...")
 # محاولة احتياطية لتحميل من PyTorch Hub إذا لم تكن الملفات محلية
 try:
 model = torch.hub.load('elder-plinius/WormGPT', 'model')
 model.eval()
 return model, None
 except Exception as e2:
 logger.error(f"Secondary load failed: {e2}")
 return None, None

# 2. معالجة الاستجابة
def run_model_inference(model, input_text):
 if model is None:
 return "خطأ: النموذج غير محمل."
 
 try:
 # تجهيز المدخلات للنموذج
 with torch.no_grad():
 inputs = model.tokenize(input_text) 
 output = model(inputs)
 
 # تحويل الناتج إلى نص
 response = model.decode(output)
 return str(response)
 except Exception as e:
 logger.error(f"Error in inference: {e}")
 return "حدث خطأ أثناء معالجة النص."

# 3. التعامل مع تحديثات التلجرام
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
 user_message = update.message.text
 model, args = context.bot_data.get('model_data', (None, None))

 if model:
 response = run_model_inference(model, user_message)
 await update.message.reply_text(response)
 else:
 await update.message.reply_text("النموذج لا يزال يتم تحميله، يرجى الانتظار قليلاً...")

# 4. التعامل مع أوامر البوت
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
 await update.message.reply_text(
 "مرحباً! أنا بوت WormGPT.\n"
 "أرسل لي أي نص وأنا سأقوم بمعالجته باستخدام الذكاء الاصطناعي."
 )

# 5. إنشاء التطبيق وبدء التشغيل
def main():
 # تحميل النموذج أولاً
 model, args = load_model()
 
 if model is None:
 print("لم يتم تحميل النموذج بنجاح. يرجى التحقق من السجلات (Logs).")
 return

 # إنشاء التطبيق
 app = ApplicationBuilder().token("9123050821:AAFjmiqz1GFXp9WGoh1oarOqAcsqRDEAP0c").build()

 # إضافة المقبضات
 app.add_handler(CommandHandler("start", start_command))
 app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

 # حفظ النموذج في bot_data
 app.bot_data['model_data'] = (model, args)

 # تشغيل البوت
 print("Starting WormGPT Telegram Bot...")
 app.run_polling()

if __name__ == "__main__":
 main()