"""
Advanced Proxy & VPN Miner Bot - Translations Module
Version: 9.0.0 Ultimate
Multi-language support (Persian, English, Azerbaijani)
"""

from typing import Dict, Optional
from config import DEFAULT_LANGUAGE

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    'fa': {
        'welcome': 'سلام! به ربات پیشرفته کنفیگ و پروکسی خوش آمدید',
        'welcome_back': 'خوش آمدید بازگشتید!',
        'help_text': '''راهنما کامل:

📊 /status - وضعیت ربات و آمار شخصی
⚙️ /settings - تنظیمات (زبان، کشور، موضوع)
🌍 /language - تغییر زبان
🌎 /country - تغییر کشور
📡 /topic - تغییر موضوع (پروکسی/VPN/هردو)
📚 /help - این راهنما
ℹ️ /info - اطلاعات ربات
⏱️ /ping - تست تاخیر
📝 /report - گزارش مشکل
💰 /donate - حمایت مالی
❤️ /myping - پینگ شبیه‌سازی شده
📋 /terms - قوانین استفاده
🔒 /privacy - حریم خصوصی
💬 /feedback - ارسال بازخورد''',
        'status_text': 'وضعیت ربات:\nکاربران فعال: {active_users}\nکانفیگ‌های زنده: {alive_configs}\nمیانگین پینگ: {avg_ping}ms\nپیام‌های ارسالی: {total_messages}',
        'settings_text': 'تنظیمات:\n🌍 زبان: {language}\n🌎 کشور: {country}\n📡 موضوع: {topic}',
        'settings_saved': '✅ تنظیمات ذخیره شد',
        'language_changed': '✅ زبان به {language} تغییر کرد',
        'country_changed': '✅ کشور به {country} تغییر کرد',
        'topic_changed': '✅ موضوع به {topic} تغییر کرد',
        'select_language': '🌍 زبان خود را انتخاب کنید:',
        'select_country': '🌎 کشور خود را انتخاب کنید:',
        'select_topic': '📡 موضوع مورد نظر را انتخاب کنید:',
        'back': '🔙 بازگشت',
        'main_menu': '📋 منوی اصلی',
        'new_config': '✨ کانفیگ جدید:\n\n📝 نوع: {type}\n🏠 هاست: {host}\n🔌 پورت: {port}\n⚡ پینگ: {ping}ms\n🟢 وضعیت: {status}',
        'config_type_label': 'نوع کانفیگ',
        'ping_label': 'تاخیر',
        'source_label': 'منبع',
        'no_active_configs': '❌ فعلاً کانفیگ فعالی موجود نیست. لطفاً بعداً تلاش کنید.',
        'admin_only': '🚫 این دستور فقط برای ادمین‌ها است',
        'invalid_command': '❌ دستور نامعتبر',
        'user_not_found': '❌ کاربر یافت نشد',
        'broadcast_sent': '✅ پیام به {count} کاربر ارسال شد',
        'broadcast_failed': '❌ خطا در ارسال پیام',
        'purge_completed': '✅ پاکسازی کامل شد. {deleted} کانفیگ حذف شد',
        'purge_failed': '❌ خطا در پاکسازی',
        'mining_completed': '✅ استخراج کامل شد. {found} کانفیگ جدید یافت شد',
        'mining_failed': '❌ خطا در استخراج',
        'backup_created': '✅ پشتیبان ایجاد شد: {path}',
        'backup_failed': '❌ خطا در ایجاد پشتیبان',
        'restore_completed': '✅ بازیابی کامل شد',
        'restore_failed': '❌ خطا در بازیابی',
        'source_added': '✅ منبع اضافه شد',
        'source_removed': '✅ منبع حذف شد',
        'source_list': '📚 لیست منابع:\n{sources}',
        'user_banned': '❌ کاربر بن شد',
        'user_unbanned': '✅ کاربر آنبن شد',
        'admin_added': '✅ کاربر ادمین شد',
        'admin_removed': '✅ ادمین حذف شد',
        'restarting': '🔄 درحال ریستارت...',
        'health_ok': '✅ ربات سالم است',
        'health_degraded': '⚠️ مشکل کوچک در ربات',
        'health_critical': '🚨 مشکل جدی در ربات',
        'report_received': '✅ گزارش شما دریافت شد',
        'feedback_received': '✅ بازخورد شما دریافت شد',
        'donate_text': '❤️ از حمایت شما متشکریم!\n\nروش‌های حمایت:\n💳 Zarinpal: [لینک]\n💳 Idpay: [لینک]',
        'terms_text': '📋 قوانین استفاده:\n\n1. استفاده برای اهداف قانونی\n2. عدم هک یا سوء استفاده\n3. احترام به حریم خصوصی دیگران\n4. عدم اسپم و تبلیغات بی‌جا',
        'privacy_text': '🔒 حریم خصوصی:\n\nما اطلاعات شما را محفوظ می‌دانیم.\nهیچ اطلاعات شخصی به ثالث داده نمی‌شود.',
        'info_text': 'ℹ️ اطلاعات ربات:\n\nنام: ربات استخراج پروکسی و VPN\nنسخه: 9.0.0 Ultimate\nکاربران: {users}\nکانفیگ‌ها: {configs}\nپیام‌ها: {messages}',
        'myping_text': 'پینگ شبیه‌سازی شده برای {country}: {ping}ms',
        'error_general': '❌ خطایی رخ داد',
        'error_timeout': '⏱️ زمان درخواست به پایان رسید',
        'error_flood': '⚠️ درخواست‌های زیادی ارسال کردید. لطفاً {seconds} ثانیه صبر کنید',
        'error_permission': '🚫 شما دسترسی ندارید',
        'error_invalid_input': '❌ ورودی نامعتبر',
        'error_already_exists': '⚠️ این مورد قبلاً موجود است',
        'error_not_found': '❌ مورد یافت نشد',
        'premium_feature': '💎 این ویژگی برای اعضای پرمیوم است',
        'premium_activated': '💎 اشتراک پرمیوم فعال شد',
        'proxies': 'پروکسی‌ها',
        'vpns': 'VPN‌ها',
        'both': 'هردو',
        'today': 'امروز',
        'this_week': 'این هفته',
        'this_month': 'این ماه',
    },
    'en': {
        'welcome': 'Hello! Welcome to Advanced Proxy & VPN Bot',
        'welcome_back': 'Welcome back!',
        'help_text': '''Complete Guide:

📊 /status - Bot status and your statistics
⚙️ /settings - Settings (language, country, topic)
🌍 /language - Change language
🌎 /country - Change country
📡 /topic - Change topic (Proxies/VPNs/Both)
📚 /help - This guide
ℹ️ /info - Bot information
⏱️ /ping - Connection test
📝 /report - Report an issue
💰 /donate - Support us
❤️ /myping - Simulated ping
📋 /terms - Terms of use
🔒 /privacy - Privacy policy
💬 /feedback - Send feedback''',
        'status_text': 'Bot Status:\nActive Users: {active_users}\nAlive Configs: {alive_configs}\nAverage Ping: {avg_ping}ms\nTotal Messages: {total_messages}',
        'settings_text': 'Settings:\n🌍 Language: {language}\n🌎 Country: {country}\n📡 Topic: {topic}',
        'settings_saved': '✅ Settings saved',
        'language_changed': '✅ Language changed to {language}',
        'country_changed': '✅ Country changed to {country}',
        'topic_changed': '✅ Topic changed to {topic}',
        'select_language': '🌍 Select your language:',
        'select_country': '🌎 Select your country:',
        'select_topic': '📡 Select your topic:',
        'back': '🔙 Back',
        'main_menu': '📋 Main Menu',
        'new_config': '✨ New Config:\n\n📝 Type: {type}\n🏠 Host: {host}\n🔌 Port: {port}\n⚡ Ping: {ping}ms\n🟢 Status: {status}',
        'config_type_label': 'Config Type',
        'ping_label': 'Latency',
        'source_label': 'Source',
        'no_active_configs': '❌ No active configs available. Try again later.',
        'admin_only': '🚫 This command is admin-only',
        'invalid_command': '❌ Invalid command',
        'user_not_found': '❌ User not found',
        'broadcast_sent': '✅ Message sent to {count} users',
        'broadcast_failed': '❌ Error sending message',
        'purge_completed': '✅ Purge completed. {deleted} configs deleted',
        'purge_failed': '❌ Error during purge',
        'mining_completed': '✅ Mining completed. {found} new configs found',
        'mining_failed': '❌ Error during mining',
        'backup_created': '✅ Backup created: {path}',
        'backup_failed': '❌ Error creating backup',
        'restore_completed': '✅ Restore completed',
        'restore_failed': '❌ Error during restore',
        'source_added': '✅ Source added',
        'source_removed': '✅ Source removed',
        'source_list': '📚 Source List:\n{sources}',
        'user_banned': '❌ User banned',
        'user_unbanned': '✅ User unbanned',
        'admin_added': '✅ User became admin',
        'admin_removed': '✅ Admin removed',
        'restarting': '🔄 Restarting...',
        'health_ok': '✅ Bot is healthy',
        'health_degraded': '⚠️ Minor issues detected',
        'health_critical': '🚨 Critical issues detected',
        'report_received': '✅ Report received',
        'feedback_received': '✅ Feedback received',
        'donate_text': '❤️ Thank you for your support!\n\nSupport options:\n💳 Zarinpal: [link]\n💳 Idpay: [link]',
        'terms_text': '📋 Terms of Use:\n\n1. Use for legal purposes only\n2. No hacking or abuse\n3. Respect others privacy\n4. No spam or unwanted ads',
        'privacy_text': '🔒 Privacy Policy:\n\nWe keep your information safe.\nNo personal data is shared with third parties.',
        'info_text': 'ℹ️ Bot Information:\n\nName: Advanced Proxy & VPN Miner Bot\nVersion: 9.0.0 Ultimate\nUsers: {users}\nConfigs: {configs}\nMessages: {messages}',
        'myping_text': 'Simulated ping for {country}: {ping}ms',
        'error_general': '❌ An error occurred',
        'error_timeout': '⏱️ Request timeout',
        'error_flood': '⚠️ Too many requests. Please wait {seconds} seconds',
        'error_permission': '🚫 Permission denied',
        'error_invalid_input': '❌ Invalid input',
        'error_already_exists': '⚠️ Already exists',
        'error_not_found': '❌ Not found',
        'premium_feature': '💎 Premium feature only',
        'premium_activated': '💎 Premium subscription activated',
        'proxies': 'Proxies',
        'vpns': 'VPNs',
        'both': 'Both',
        'today': 'Today',
        'this_week': 'This Week',
        'this_month': 'This Month',
    },
    'az': {
        'welcome': 'Salam! Qabaqcıl Proxy və VPN Bot-a xoş gəlmisiniz',
        'welcome_back': 'Yenidən xoş gəlmisiniz!',
        'help_text': '''Tam Rəhbər:

📊 /status - Bot vəziyyəti və sizin statistika
⚙️ /settings - Ayarlar (dil, ölkə, mövzu)
🌍 /language - Dili dəyişdirin
🌎 /country - Ölkəni dəyişdirin
📡 /topic - Mövzunu dəyişdirin
📚 /help - Bu rəhbər
ℹ️ /info - Bot məlumatı
⏱️ /ping - Bağlantı testi
📝 /report - Problem bildirin
💰 /donate - Bizi dəstəkləyin
❤️ /myping - Simulyasiya ping
📋 /terms - İstifadə şərtləri
🔒 /privacy - Gizlilik siyasəti
💬 /feedback - Rəy göndərin''',
        'status_text': 'Bot Vəziyyəti:\nFəal İstifadəçilər: {active_users}\nCanlı Konfiqurasliyalar: {alive_configs}\nOrta Ping: {avg_ping}ms\nCəmi Mesajlar: {total_messages}',
        'settings_text': 'Ayarlar:\n🌍 Dil: {language}\n🌎 Ölkə: {country}\n📡 Mövzu: {topic}',
        'settings_saved': '✅ Ayarlar saxlanıldı',
        'language_changed': '✅ Dil {language} olaraq dəyişdirildi',
        'country_changed': '✅ Ölkə {country} olaraq dəyişdirildi',
        'topic_changed': '✅ Mövzu {topic} olaraq dəyişdirildi',
        'select_language': '🌍 Dilinizi seçin:',
        'select_country': '🌎 Ölkənizi seçin:',
        'select_topic': '📡 Mövzunuzu seçin:',
        'back': '🔙 Geri',
        'main_menu': '📋 Əsas Menyü',
        'new_config': '✨ Yeni Konfiqurasliya:\n\n📝 Tip: {type}\n🏠 Host: {host}\n🔌 Port: {port}\n⚡ Ping: {ping}ms\n🟢 Vəziyyət: {status}',
        'config_type_label': 'Konfiq Tipi',
        'ping_label': 'Gəzikdirmə',
        'source_label': 'Mənbə',
        'no_active_configs': '❌ Canlı konfiq yoxdur. Sonra yenə cəhd edin.',
        'admin_only': '🚫 Bu əmr yalnız admin üçündür',
        'invalid_command': '❌ Etibarsız əmr',
        'user_not_found': '❌ İstifadəçi tapılmadı',
        'broadcast_sent': '✅ Mesaj {count} istifadəçiyə göndərildi',
        'broadcast_failed': '❌ Mesaj göndərərkən xəta',
        'purge_completed': '✅ Təmizləmə tamamlandı. {deleted} konfiq silindi',
        'purge_failed': '❌ Təmizləmə zamanı xəta',
        'mining_completed': '✅ Mədənçilik tamamlandı. {found} yeni konfiq tapıldı',
        'mining_failed': '❌ Mədənçilik zamanı xəta',
        'backup_created': '✅ Ehtiyat nüsxə yaradıldı: {path}',
        'backup_failed': '❌ Ehtiyat nüsxə yaradarkən xəta',
        'restore_completed': '✅ Bərpa tamamlandı',
        'restore_failed': '❌ Bərpa zamanı xəta',
        'source_added': '✅ Mənbə əlavə edildi',
        'source_removed': '✅ Mənbə silindi',
        'source_list': '📚 Mənbə Siyahısı:\n{sources}',
        'user_banned': '❌ İstifadəçi qadağan edildi',
        'user_unbanned': '✅ İstifadəçi qadağan olmadı',
        'admin_added': '✅ İstifadəçi admin oldu',
        'admin_removed': '✅ Admin silindi',
        'restarting': '🔄 Yenidən başlama...',
        'health_ok': '✅ Bot sağlamdır',
        'health_degraded': '⚠️ Kiçik problemlər var',
        'health_critical': '🚨 Ciddi problemlər var',
        'report_received': '✅ Raport alındı',
        'feedback_received': '✅ Rəy alındı',
        'donate_text': '❤️ Dəstəyiniz üçün teşəkkür!\n\nDəstək seçimləri:\n💳 Zarinpal: [link]\n💳 Idpay: [link]',
        'terms_text': '📋 İstifadə Şərtləri:\n\n1. Yalnız qanuni məqsədlər üçün istifadə\n2. Heç bir hacker və ya sui-istifadə\n3. Başqalarının gizliliyinə hörmət\n4. Spam yoxdur',
        'privacy_text': '🔒 Gizlilik Siyasəti:\n\nBiz sizin məlumatlarınızı qoruyan.\nHiç bir şəxsi məlumat üçüncü şəxslərə verilmir.',
        'info_text': 'ℹ️ Bot Məlumatı:\n\nAdı: Qabaqcıl Proxy və VPN Mədənçi Bot\nVersiiya: 9.0.0 Ultimate\nİstifadəçilər: {users}\nKonfiqurasliyalar: {configs}\nMessedjlər: {messages}',
        'myping_text': '{country} üçün simulyasiya ping: {ping}ms',
        'error_general': '❌ Xəta baş verdi',
        'error_timeout': '⏱️ Sorğunun vaxtı başa çatdı',
        'error_flood': '⚠️ Çox sayda sorğu. Lütfən {seconds} saniyə gözləyin',
        'error_permission': '🚫 İcazə yoxdur',
        'error_invalid_input': '❌ Etibarsız giriş',
        'error_already_exists': '⚠️ Artıq mövcuddur',
        'error_not_found': '❌ Tapılmadı',
        'premium_feature': '💎 Yalnız premium xüsusiyyət',
        'premium_activated': '💎 Premium abonəlik aktivləşdirildi',
        'proxies': 'Proksilər',
        'vpns': 'VPN‌lər',
        'both': 'Hər ikisi',
        'today': 'Bugün',
        'this_week': 'Bu Həftə',
        'this_month': 'Bu Ay',
    }
}

def get_text(key: str, language: Optional[str] = None, **kwargs) -> str:
    """Get translated text"""
    if language is None:
        language = DEFAULT_LANGUAGE
    
    if language not in TRANSLATIONS:
        language = DEFAULT_LANGUAGE
    
    text = TRANSLATIONS.get(language, {}).get(key, key)
    
    # Format with kwargs
    try:
        return text.format(**kwargs)
    except KeyError:
        return text

def get_all_texts(language: Optional[str] = None) -> Dict[str, str]:
    """Get all texts for language"""
    if language is None:
        language = DEFAULT_LANGUAGE
    
    if language not in TRANSLATIONS:
        language = DEFAULT_LANGUAGE
    
    return TRANSLATIONS[language]
