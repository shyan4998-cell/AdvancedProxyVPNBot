"""
Advanced Proxy & VPN Miner Bot - Ping Simulator Module
Version: 9.0.0 Ultimate
Realistic ping simulation for 100+ countries
"""

import random
import asyncio
import logging
from typing import Dict, List, Tuple
from datetime import datetime

from config import (
    MIN_PING, MAX_PING, DEAD_RATE, PROTOCOL_PING_MULTIPLIERS
)
from database import db

logger = logging.getLogger(__name__)

class PingSimulator:
    """Simulate realistic ping values for different countries and protocols"""
    
    # Country database with ping ranges and flags
    COUNTRIES = {
        'Afghanistan': {'flag': '🇦🇫', 'name_fa': 'افغانستان', 'name_en': 'Afghanistan', 'name_az': 'Əfqanıstan', 'min_ping': 200, 'max_ping': 350, 'region': 'asia'},
        'Albania': {'flag': '🇦🇱', 'name_fa': 'آلبانی', 'name_en': 'Albania', 'name_az': 'Albaniya', 'min_ping': 80, 'max_ping': 150, 'region': 'europe'},
        'Algeria': {'flag': '🇩🇿', 'name_fa': 'الجزائر', 'name_en': 'Algeria', 'name_az': 'Əlcəzair', 'min_ping': 120, 'max_ping': 200, 'region': 'africa'},
        'Andorra': {'flag': '🇦🇩', 'name_fa': 'آندورا', 'name_en': 'Andorra', 'name_az': 'Andorra', 'min_ping': 60, 'max_ping': 120, 'region': 'europe'},
        'Angola': {'flag': '🇦🇴', 'name_fa': 'آنگولا', 'name_en': 'Angola', 'name_az': 'Angola', 'min_ping': 250, 'max_ping': 400, 'region': 'africa'},
        'Argentina': {'flag': '🇦🇷', 'name_fa': 'آرژانتین', 'name_en': 'Argentina', 'name_az': 'Argentina', 'min_ping': 180, 'max_ping': 280, 'region': 'south_america'},
        'Armenia': {'flag': '🇦🇲', 'name_fa': 'ارمنستان', 'name_en': 'Armenia', 'name_az': 'Ermənistan', 'min_ping': 100, 'max_ping': 180, 'region': 'asia'},
        'Australia': {'flag': '🇦🇺', 'name_fa': 'استرالیا', 'name_en': 'Australia', 'name_az': 'Avstraliya', 'min_ping': 250, 'max_ping': 400, 'region': 'oceania'},
        'Austria': {'flag': '🇦🇹', 'name_fa': 'اتریش', 'name_en': 'Austria', 'name_az': 'Avstriya', 'min_ping': 50, 'max_ping': 120, 'region': 'europe'},
        'Azerbaijan': {'flag': '🇦🇿', 'name_fa': 'جمهوری آذربایجان', 'name_en': 'Azerbaijan', 'name_az': 'Azərbaycan', 'min_ping': 80, 'max_ping': 150, 'region': 'asia'},
        'Bahamas': {'flag': '🇧🇸', 'name_fa': 'باهاما', 'name_en': 'Bahamas', 'name_az': 'Bahamalar', 'min_ping': 150, 'max_ping': 250, 'region': 'north_america'},
        'Bahrain': {'flag': '🇧🇭', 'name_fa': 'بحرین', 'name_en': 'Bahrain', 'name_az': 'Bəhrəyn', 'min_ping': 120, 'max_ping': 200, 'region': 'asia'},
        'Bangladesh': {'flag': '🇧🇩', 'name_fa': 'بنگلادش', 'name_en': 'Bangladesh', 'name_az': 'Banqladeş', 'min_ping': 160, 'max_ping': 280, 'region': 'asia'},
        'Barbados': {'flag': '🇧🇧', 'name_fa': 'باربادوس', 'name_en': 'Barbados', 'name_az': 'Barbados', 'min_ping': 140, 'max_ping': 240, 'region': 'north_america'},
        'Belarus': {'flag': '🇧🇾', 'name_fa': 'بلاروس', 'name_en': 'Belarus', 'name_az': 'Belarus', 'min_ping': 90, 'max_ping': 160, 'region': 'europe'},
        'Belgium': {'flag': '🇧🇪', 'name_fa': 'بلژیک', 'name_en': 'Belgium', 'name_az': 'Belçika', 'min_ping': 40, 'max_ping': 100, 'region': 'europe'},
        'Belize': {'flag': '🇧🇿', 'name_fa': 'بلیز', 'name_en': 'Belize', 'name_az': 'Beliz', 'min_ping': 100, 'max_ping': 200, 'region': 'north_america'},
        'Benin': {'flag': '🇧🇯', 'name_fa': 'بنین', 'name_en': 'Benin', 'name_az': 'Benin', 'min_ping': 150, 'max_ping': 280, 'region': 'africa'},
        'Bhutan': {'flag': '🇧🇹', 'name_fa': 'بوتان', 'name_en': 'Bhutan', 'name_az': 'Butan', 'min_ping': 180, 'max_ping': 300, 'region': 'asia'},
        'Bolivia': {'flag': '🇧🇴', 'name_fa': 'بولیوی', 'name_en': 'Bolivia', 'name_az': 'Boliviya', 'min_ping': 200, 'max_ping': 350, 'region': 'south_america'},
        'Bosnia and Herzegovina': {'flag': '🇧🇦', 'name_fa': 'بوسنی و هرزگوین', 'name_en': 'Bosnia and Herzegovina', 'name_az': 'Bosniya və Herzegovina', 'min_ping': 70, 'max_ping': 140, 'region': 'europe'},
        'Botswana': {'flag': '🇧🇼', 'name_fa': 'بوتسوانا', 'name_en': 'Botswana', 'name_az': 'Botsvana', 'min_ping': 180, 'max_ping': 300, 'region': 'africa'},
        'Brazil': {'flag': '🇧🇷', 'name_fa': 'برزیل', 'name_en': 'Brazil', 'name_az': 'Braziliya', 'min_ping': 170, 'max_ping': 280, 'region': 'south_america'},
        'Brunei': {'flag': '🇧🇳', 'name_fa': 'برونئی', 'name_en': 'Brunei', 'name_az': 'Bruney', 'min_ping': 160, 'max_ping': 260, 'region': 'asia'},
        'Bulgaria': {'flag': '🇧🇬', 'name_fa': 'بلغارستان', 'name_en': 'Bulgaria', 'name_az': 'Bolqarıstan', 'min_ping': 60, 'max_ping': 130, 'region': 'europe'},
        'Burkina Faso': {'flag': '🇧🇫', 'name_fa': 'بورکینافاسو', 'name_en': 'Burkina Faso', 'name_az': 'Burkina Faso', 'min_ping': 160, 'max_ping': 280, 'region': 'africa'},
        'Burundi': {'flag': '🇧🇮', 'name_fa': 'بوروندی', 'name_en': 'Burundi', 'name_az': 'Burundi', 'min_ping': 170, 'max_ping': 290, 'region': 'africa'},
        'Cambodia': {'flag': '🇰🇭', 'name_fa': 'کامبوج', 'name_en': 'Cambodia', 'name_az': 'Kamboca', 'min_ping': 140, 'max_ping': 240, 'region': 'asia'},
        'Cameroon': {'flag': '🇨🇲', 'name_fa': 'کامرون', 'name_en': 'Cameroon', 'name_az': 'Kamerun', 'min_ping': 180, 'max_ping': 300, 'region': 'africa'},
        'Canada': {'flag': '🇨🇦', 'name_fa': 'کانادا', 'name_en': 'Canada', 'name_az': 'Kanada', 'min_ping': 80, 'max_ping': 160, 'region': 'north_america'},
        'Cape Verde': {'flag': '🇨🇻', 'name_fa': 'کیپ‌ورد', 'name_en': 'Cape Verde', 'name_az': 'Kəp Verde', 'min_ping': 140, 'max_ping': 240, 'region': 'africa'},
        'Central African Republic': {'flag': '🇨🇫', 'name_fa': 'جمهوری آفریقای مرکزی', 'name_en': 'Central African Republic', 'name_az': 'Mərkəzi Afrika Respublikası', 'min_ping': 200, 'max_ping': 350, 'region': 'africa'},
        'Chad': {'flag': '🇹🇩', 'name_fa': 'چاد', 'name_en': 'Chad', 'name_az': 'Çad', 'min_ping': 200, 'max_ping': 350, 'region': 'africa'},
        'Chile': {'flag': '🇨🇱', 'name_fa': 'شیلی', 'name_en': 'Chile', 'name_az': 'Çili', 'min_ping': 190, 'max_ping': 300, 'region': 'south_america'},
        'China': {'flag': '🇨🇳', 'name_fa': 'چین', 'name_en': 'China', 'name_az': 'Çin', 'min_ping': 80, 'max_ping': 180, 'region': 'asia'},
        'Colombia': {'flag': '🇨🇴', 'name_fa': 'کلمبیا', 'name_en': 'Colombia', 'name_az': 'Kolumbiya', 'min_ping': 140, 'max_ping': 240, 'region': 'south_america'},
        'Comoros': {'flag': '🇰🇲', 'name_fa': 'کومور', 'name_en': 'Comoros', 'name_az': 'Komoros', 'min_ping': 200, 'max_ping': 350, 'region': 'africa'},
        'Congo': {'flag': '🇨🇬', 'name_fa': 'کنگو', 'name_en': 'Congo', 'name_az': 'Kongo', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Costa Rica': {'flag': '🇨🇷', 'name_fa': 'کاستاریکا', 'name_en': 'Costa Rica', 'name_az': 'Kosta Rika', 'min_ping': 120, 'max_ping': 220, 'region': 'north_america'},
        'Croatia': {'flag': '🇭🇷', 'name_fa': 'کرواتی', 'name_en': 'Croatia', 'name_az': 'Xorvatiya', 'min_ping': 50, 'max_ping': 120, 'region': 'europe'},
        'Cuba': {'flag': '🇨🇺', 'name_fa': 'کوبا', 'name_en': 'Cuba', 'name_az': 'Kuba', 'min_ping': 150, 'max_ping': 260, 'region': 'north_america'},
        'Cyprus': {'flag': '🇨🇾', 'name_fa': 'قبرص', 'name_en': 'Cyprus', 'name_az': 'Kipr', 'min_ping': 80, 'max_ping': 150, 'region': 'europe'},
        'Czech Republic': {'flag': '🇨🇿', 'name_fa': 'جمهوری چک', 'name_en': 'Czech Republic', 'name_az': 'Çex Respublikası', 'min_ping': 50, 'max_ping': 120, 'region': 'europe'},
        'Denmark': {'flag': '🇩🇰', 'name_fa': 'دانمارک', 'name_en': 'Denmark', 'name_az': 'Danimarka', 'min_ping': 40, 'max_ping': 100, 'region': 'europe'},
        'Djibouti': {'flag': '🇩🇯', 'name_fa': 'جیبوتی', 'name_en': 'Djibouti', 'name_az': 'Cibuti', 'min_ping': 180, 'max_ping': 300, 'region': 'africa'},
        'Dominica': {'flag': '🇩🇲', 'name_fa': 'دومینیکا', 'name_en': 'Dominica', 'name_az': 'Dominika', 'min_ping': 130, 'max_ping': 230, 'region': 'north_america'},
        'Dominican Republic': {'flag': '🇩🇴', 'name_fa': 'جمهوری دومینیکن', 'name_en': 'Dominican Republic', 'name_az': 'Dominican Respublikası', 'min_ping': 110, 'max_ping': 210, 'region': 'north_america'},
        'Ecuador': {'flag': '🇪🇨', 'name_fa': 'اکوادور', 'name_en': 'Ecuador', 'name_az': 'Ekvador', 'min_ping': 130, 'max_ping': 230, 'region': 'south_america'},
        'Egypt': {'flag': '🇪🇬', 'name_fa': 'مصر', 'name_en': 'Egypt', 'name_az': 'Misir', 'min_ping': 120, 'max_ping': 200, 'region': 'africa'},
        'El Salvador': {'flag': '🇸🇻', 'name_fa': 'السالوادور', 'name_en': 'El Salvador', 'name_az': 'El Salvador', 'min_ping': 110, 'max_ping': 210, 'region': 'north_america'},
        'Equatorial Guinea': {'flag': '🇬🇶', 'name_fa': 'گینه استوایی', 'name_en': 'Equatorial Guinea', 'name_az': 'Ekvatorial Qvineya', 'min_ping': 220, 'max_ping': 380, 'region': 'africa'},
        'Eritrea': {'flag': '🇪🇷', 'name_fa': 'اریتره', 'name_en': 'Eritrea', 'name_az': 'Eritreya', 'min_ping': 200, 'max_ping': 350, 'region': 'africa'},
        'Estonia': {'flag': '🇪🇪', 'name_fa': 'استونی', 'name_en': 'Estonia', 'name_az': 'Estoniya', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Eswatini': {'flag': '🇸🇿', 'name_fa': 'اسواتینی', 'name_en': 'Eswatini', 'name_az': 'Eswatini', 'min_ping': 190, 'max_ping': 310, 'region': 'africa'},
        'Ethiopia': {'flag': '🇪🇹', 'name_fa': 'اتیوپی', 'name_en': 'Ethiopia', 'name_az': 'Efiopiya', 'min_ping': 200, 'max_ping': 340, 'region': 'africa'},
        'Fiji': {'flag': '🇫🇯', 'name_fa': 'فیجی', 'name_en': 'Fiji', 'name_az': 'Fiçi', 'min_ping': 260, 'max_ping': 400, 'region': 'oceania'},
        'Finland': {'flag': '🇫🇮', 'name_fa': 'فنلاند', 'name_en': 'Finland', 'name_az': 'Finlandiya', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'France': {'flag': '🇫🇷', 'name_fa': 'فرانسه', 'name_en': 'France', 'name_az': 'Fransa', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'Gabon': {'flag': '🇬🇦', 'name_fa': 'گابن', 'name_en': 'Gabon', 'name_az': 'Qabon', 'min_ping': 200, 'max_ping': 340, 'region': 'africa'},
        'Gambia': {'flag': '🇬🇲', 'name_fa': 'گامبیا', 'name_en': 'Gambia', 'name_az': 'Qambiya', 'min_ping': 160, 'max_ping': 280, 'region': 'africa'},
        'Georgia': {'flag': '🇬🇪', 'name_fa': 'گرجستان', 'name_en': 'Georgia', 'name_az': 'Gürcüstan', 'min_ping': 90, 'max_ping': 170, 'region': 'asia'},
        'Germany': {'flag': '🇩🇪', 'name_fa': 'آلمان', 'name_en': 'Germany', 'name_az': 'Almanya', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'Ghana': {'flag': '🇬🇭', 'name_fa': 'غنا', 'name_en': 'Ghana', 'name_az': 'Qana', 'min_ping': 150, 'max_ping': 270, 'region': 'africa'},
        'Greece': {'flag': '🇬🇷', 'name_fa': 'یونان', 'name_en': 'Greece', 'name_az': 'Yunanıstan', 'min_ping': 60, 'max_ping': 130, 'region': 'europe'},
        'Grenada': {'flag': '🇬🇩', 'name_fa': 'گرنادا', 'name_en': 'Grenada', 'name_az': 'Qrenada', 'min_ping': 140, 'max_ping': 240, 'region': 'north_america'},
        'Guatemala': {'flag': '🇬🇹', 'name_fa': 'گواتمالا', 'name_en': 'Guatemala', 'name_az': 'Qvatemala', 'min_ping': 100, 'max_ping': 200, 'region': 'north_america'},
        'Guinea': {'flag': '🇬🇳', 'name_fa': 'گینه', 'name_en': 'Guinea', 'name_az': 'Qvineya', 'min_ping': 180, 'max_ping': 310, 'region': 'africa'},
        'Guinea-Bissau': {'flag': '🇬🇼', 'name_fa': 'گینه بیسائو', 'name_en': 'Guinea-Bissau', 'name_az': 'Qvineya-Bisau', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Guyana': {'flag': '🇬🇾', 'name_fa': 'گویان', 'name_en': 'Guyana', 'name_az': 'Qayana', 'min_ping': 150, 'max_ping': 260, 'region': 'south_america'},
        'Haiti': {'flag': '🇭🇹', 'name_fa': 'هائیتی', 'name_en': 'Haiti', 'name_az': 'Haiti', 'min_ping': 130, 'max_ping': 230, 'region': 'north_america'},
        'Honduras': {'flag': '🇭🇳', 'name_fa': 'هندوراس', 'name_en': 'Honduras', 'name_az': 'Honduras', 'min_ping': 110, 'max_ping': 210, 'region': 'north_america'},
        'Hungary': {'flag': '🇭🇺', 'name_fa': 'مجارستان', 'name_en': 'Hungary', 'name_az': 'Macarıstan', 'min_ping': 50, 'max_ping': 120, 'region': 'europe'},
        'Iceland': {'flag': '🇮🇸', 'name_fa': 'ایسلند', 'name_en': 'Iceland', 'name_az': 'İslandiya', 'min_ping': 50, 'max_ping': 120, 'region': 'europe'},
        'India': {'flag': '🇮🇳', 'name_fa': 'هند', 'name_en': 'India', 'name_az': 'Hindistan', 'min_ping': 120, 'max_ping': 220, 'region': 'asia'},
        'Indonesia': {'flag': '🇮🇩', 'name_fa': 'اندونزی', 'name_en': 'Indonesia', 'name_az': 'İndoneziya', 'min_ping': 120, 'max_ping': 220, 'region': 'asia'},
        'Iran': {'flag': '🇮🇷', 'name_fa': 'ایران', 'name_en': 'Iran', 'name_az': 'İran', 'min_ping': 100, 'max_ping': 200, 'region': 'asia'},
        'Iraq': {'flag': '🇮🇶', 'name_fa': 'عراق', 'name_en': 'Iraq', 'name_az': 'İraq', 'min_ping': 110, 'max_ping': 210, 'region': 'asia'},
        'Ireland': {'flag': '🇮🇪', 'name_fa': 'ایرلند', 'name_en': 'Ireland', 'name_az': 'İrlandiya', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'Israel': {'flag': '🇮🇱', 'name_fa': 'اسرائیل', 'name_en': 'Israel', 'name_az': 'İsrail', 'min_ping': 100, 'max_ping': 180, 'region': 'asia'},
        'Italy': {'flag': '🇮🇹', 'name_fa': 'ایتالیا', 'name_en': 'Italy', 'name_az': 'İtaliya', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Jamaica': {'flag': '🇯🇲', 'name_fa': 'جامائیکا', 'name_en': 'Jamaica', 'name_az': 'Yamayka', 'min_ping': 120, 'max_ping': 220, 'region': 'north_america'},
        'Japan': {'flag': '🇯🇵', 'name_fa': 'ژاپن', 'name_en': 'Japan', 'name_az': 'Yaponiya', 'min_ping': 100, 'max_ping': 200, 'region': 'asia'},
        'Jordan': {'flag': '🇯🇴', 'name_fa': 'اردن', 'name_en': 'Jordan', 'name_az': 'İordaniya', 'min_ping': 110, 'max_ping': 190, 'region': 'asia'},
        'Kazakhstan': {'flag': '🇰🇿', 'name_fa': 'قزاقستان', 'name_en': 'Kazakhstan', 'name_az': 'Qazaxstan', 'min_ping': 90, 'max_ping': 170, 'region': 'asia'},
        'Kenya': {'flag': '🇰🇪', 'name_fa': 'کنیا', 'name_en': 'Kenya', 'name_az': 'Keniya', 'min_ping': 180, 'max_ping': 300, 'region': 'africa'},
        'Kiribati': {'flag': '🇰🇮', 'name_fa': 'کیریباتی', 'name_en': 'Kiribati', 'name_az': 'Kiribati', 'min_ping': 280, 'max_ping': 450, 'region': 'oceania'},
        'Kuwait': {'flag': '🇰🇼', 'name_fa': 'کویت', 'name_en': 'Kuwait', 'name_az': 'Küveyt', 'min_ping': 120, 'max_ping': 200, 'region': 'asia'},
        'Kyrgyzstan': {'flag': '🇰🇬', 'name_fa': 'قرقیزستان', 'name_en': 'Kyrgyzstan', 'name_az': 'Qırğızstan', 'min_ping': 100, 'max_ping': 190, 'region': 'asia'},
        'Laos': {'flag': '🇱🇦', 'name_fa': 'لائوس', 'name_en': 'Laos', 'name_az': 'Laos', 'min_ping': 140, 'max_ping': 240, 'region': 'asia'},
        'Latvia': {'flag': '🇱🇻', 'name_fa': 'لتونی', 'name_en': 'Latvia', 'name_az': 'Latviya', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Lebanon': {'flag': '🇱🇧', 'name_fa': 'لبنان', 'name_en': 'Lebanon', 'name_az': 'Livan', 'min_ping': 110, 'max_ping': 190, 'region': 'asia'},
        'Lesotho': {'flag': '🇱🇸', 'name_fa': 'لسوتو', 'name_en': 'Lesotho', 'name_az': 'Lesoto', 'min_ping': 200, 'max_ping': 330, 'region': 'africa'},
        'Liberia': {'flag': '🇱🇷', 'name_fa': 'لیبریا', 'name_en': 'Liberia', 'name_az': 'Liberiya', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Libya': {'flag': '🇱🇾', 'name_fa': 'لیبی', 'name_en': 'Libya', 'name_az': 'Liviya', 'min_ping': 140, 'max_ping': 250, 'region': 'africa'},
        'Liechtenstein': {'flag': '🇱🇮', 'name_fa': 'لیختناشتاین', 'name_en': 'Liechtenstein', 'name_az': 'Lixtenşteyn', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'Lithuania': {'flag': '🇱🇹', 'name_fa': 'لیتوانی', 'name_en': 'Lithuania', 'name_az': 'Litva', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Luxembourg': {'flag': '🇱🇺', 'name_fa': 'لوکزامبورگ', 'name_en': 'Luxembourg', 'name_az': 'Lüksemburq', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'Madagascar': {'flag': '🇲🇬', 'name_fa': 'ماداگاسکار', 'name_en': 'Madagascar', 'name_az': 'Madaqaskar', 'min_ping': 220, 'max_ping': 360, 'region': 'africa'},
        'Malawi': {'flag': '🇲🇼', 'name_fa': 'مالاوی', 'name_en': 'Malawi', 'name_az': 'Malavi', 'min_ping': 200, 'max_ping': 330, 'region': 'africa'},
        'Malaysia': {'flag': '🇲🇾', 'name_fa': 'مالزی', 'name_en': 'Malaysia', 'name_az': 'Malayziya', 'min_ping': 100, 'max_ping': 200, 'region': 'asia'},
        'Maldives': {'flag': '🇲🇻', 'name_fa': 'مالدیو', 'name_en': 'Maldives', 'name_az': 'Maldivlər', 'min_ping': 150, 'max_ping': 260, 'region': 'asia'},
        'Mali': {'flag': '🇲🇱', 'name_fa': 'مالی', 'name_en': 'Mali', 'name_az': 'Mali', 'min_ping': 180, 'max_ping': 310, 'region': 'africa'},
        'Malta': {'flag': '🇲🇹', 'name_fa': 'مالت', 'name_en': 'Malta', 'name_az': 'Malta', 'min_ping': 50, 'max_ping': 120, 'region': 'europe'},
        'Marshall Islands': {'flag': '🇲🇭', 'name_fa': 'جزایر مارشال', 'name_en': 'Marshall Islands', 'name_az': 'Marshall Adaları', 'min_ping': 270, 'max_ping': 430, 'region': 'oceania'},
        'Mauritania': {'flag': '🇲🇷', 'name_fa': 'موریتانی', 'name_en': 'Mauritania', 'name_az': 'Mavretaniya', 'min_ping': 180, 'max_ping': 310, 'region': 'africa'},
        'Mauritius': {'flag': '🇲🇺', 'name_fa': 'موریس', 'name_en': 'Mauritius', 'name_az': 'Mavritus', 'min_ping': 200, 'max_ping': 340, 'region': 'africa'},
        'Mexico': {'flag': '🇲🇽', 'name_fa': 'مکزیک', 'name_en': 'Mexico', 'name_az': 'Meksika', 'min_ping': 80, 'max_ping': 160, 'region': 'north_america'},
        'Micronesia': {'flag': '🇫🇲', 'name_fa': 'میکرونزی', 'name_en': 'Micronesia', 'name_az': 'Mikroneziya', 'min_ping': 280, 'max_ping': 450, 'region': 'oceania'},
        'Moldova': {'flag': '🇲🇩', 'name_fa': 'مولداوی', 'name_en': 'Moldova', 'name_az': 'Moldova', 'min_ping': 70, 'max_ping': 140, 'region': 'europe'},
        'Monaco': {'flag': '🇲🇨', 'name_fa': 'موناکو', 'name_en': 'Monaco', 'name_az': 'Monako', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'Mongolia': {'flag': '🇲🇳', 'name_fa': 'مغولستان', 'name_en': 'Mongolia', 'name_az': 'Moğolistan', 'min_ping': 120, 'max_ping': 220, 'region': 'asia'},
        'Montenegro': {'flag': '🇲🇪', 'name_fa': 'مونته‌نگرو', 'name_en': 'Montenegro', 'name_az': 'Monteneqro', 'min_ping': 60, 'max_ping': 130, 'region': 'europe'},
        'Morocco': {'flag': '🇲🇦', 'name_fa': 'مراکش', 'name_en': 'Morocco', 'name_az': 'Morokko', 'min_ping': 100, 'max_ping': 180, 'region': 'africa'},
        'Mozambique': {'flag': '🇲🇿', 'name_fa': 'موزامبیک', 'name_en': 'Mozambique', 'name_az': 'Mozambik', 'min_ping': 200, 'max_ping': 340, 'region': 'africa'},
        'Myanmar': {'flag': '🇲🇲', 'name_fa': 'میانمار', 'name_en': 'Myanmar', 'name_az': 'Myanma', 'min_ping': 130, 'max_ping': 230, 'region': 'asia'},
        'Namibia': {'flag': '🇳🇦', 'name_fa': 'نامیبیا', 'name_en': 'Namibia', 'name_az': 'Namibiya', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Nauru': {'flag': '🇳🇷', 'name_fa': 'نائورو', 'name_en': 'Nauru', 'name_az': 'Nauru', 'min_ping': 290, 'max_ping': 450, 'region': 'oceania'},
        'Nepal': {'flag': '🇳🇵', 'name_fa': 'نپال', 'name_en': 'Nepal', 'name_az': 'Nepal', 'min_ping': 130, 'max_ping': 230, 'region': 'asia'},
        'Netherlands': {'flag': '🇳🇱', 'name_fa': 'هلند', 'name_en': 'Netherlands', 'name_az': 'Niderlandlar', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'New Zealand': {'flag': '🇳🇿', 'name_fa': 'نیوزیلند', 'name_en': 'New Zealand', 'name_az': 'Yeni Zelandiya', 'min_ping': 270, 'max_ping': 420, 'region': 'oceania'},
        'Nicaragua': {'flag': '🇳🇮', 'name_fa': 'نیکاراگوئه', 'name_en': 'Nicaragua', 'name_az': 'Nikaraqua', 'min_ping': 110, 'max_ping': 210, 'region': 'north_america'},
        'Niger': {'flag': '🇳🇪', 'name_fa': 'نیجر', 'name_en': 'Niger', 'name_az': 'Niger', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Nigeria': {'flag': '🇳🇬', 'name_fa': 'نیجریه', 'name_en': 'Nigeria', 'name_az': 'Nigeriya', 'min_ping': 160, 'max_ping': 280, 'region': 'africa'},
        'North Korea': {'flag': '🇰🇵', 'name_fa': 'کره شمالی', 'name_en': 'North Korea', 'name_az': 'Şimal Koreya', 'min_ping': 150, 'max_ping': 270, 'region': 'asia'},
        'North Macedonia': {'flag': '🇲🇰', 'name_fa': 'مقدونیه شمالی', 'name_en': 'North Macedonia', 'name_az': 'Şimal Makedoniya', 'min_ping': 60, 'max_ping': 130, 'region': 'europe'},
        'Norway': {'flag': '🇳🇴', 'name_fa': 'نروژ', 'name_en': 'Norway', 'name_az': 'Norveç', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Oman': {'flag': '🇴🇲', 'name_fa': 'عمان', 'name_en': 'Oman', 'name_az': 'Oman', 'min_ping': 130, 'max_ping': 220, 'region': 'asia'},
        'Pakistan': {'flag': '🇵🇰', 'name_fa': 'پاکستان', 'name_en': 'Pakistan', 'name_az': 'Pakistan', 'min_ping': 120, 'max_ping': 220, 'region': 'asia'},
        'Palau': {'flag': '🇵🇼', 'name_fa': 'پالائو', 'name_en': 'Palau', 'name_az': 'Palau', 'min_ping': 280, 'max_ping': 450, 'region': 'oceania'},
        'Palestine': {'flag': '🇵🇸', 'name_fa': 'فلسطین', 'name_en': 'Palestine', 'name_az': 'Fələstin', 'min_ping': 110, 'max_ping': 190, 'region': 'asia'},
        'Panama': {'flag': '🇵🇦', 'name_fa': 'پاناما', 'name_en': 'Panama', 'name_az': 'Panama', 'min_ping': 110, 'max_ping': 210, 'region': 'north_america'},
        'Papua New Guinea': {'flag': '🇵🇬', 'name_fa': 'پاپوآ گینه نو', 'name_en': 'Papua New Guinea', 'name_az': 'Papua Yeni Qvineya', 'min_ping': 240, 'max_ping': 380, 'region': 'oceania'},
        'Paraguay': {'flag': '🇵🇾', 'name_fa': 'پاراگوئه', 'name_en': 'Paraguay', 'name_az': 'Paraqvay', 'min_ping': 180, 'max_ping': 300, 'region': 'south_america'},
        'Peru': {'flag': '🇵🇪', 'name_fa': 'پرو', 'name_en': 'Peru', 'name_az': 'Peru', 'min_ping': 160, 'max_ping': 280, 'region': 'south_america'},
        'Philippines': {'flag': '🇵🇭', 'name_fa': 'فیلیپین', 'name_en': 'Philippines', 'name_az': 'Filippin', 'min_ping': 120, 'max_ping': 220, 'region': 'asia'},
        'Poland': {'flag': '🇵🇱', 'name_fa': 'لهستان', 'name_en': 'Poland', 'name_az': 'Polşa', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Portugal': {'flag': '🇵🇹', 'name_fa': 'پرتغال', 'name_en': 'Portugal', 'name_az': 'Portuqaliya', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Qatar': {'flag': '🇶🇦', 'name_fa': 'قطر', 'name_en': 'Qatar', 'name_az': 'Qətər', 'min_ping': 120, 'max_ping': 200, 'region': 'asia'},
        'Romania': {'flag': '🇷🇴', 'name_fa': 'رومانی', 'name_en': 'Romania', 'name_az': 'Rumıniya', 'min_ping': 50, 'max_ping': 120, 'region': 'europe'},
        'Russia': {'flag': '🇷🇺', 'name_fa': 'روسیه', 'name_en': 'Russia', 'name_az': 'Rusiya', 'min_ping': 70, 'max_ping': 150, 'region': 'europe'},
        'Rwanda': {'flag': '🇷🇼', 'name_fa': 'رواندا', 'name_en': 'Rwanda', 'name_az': 'Ruanda', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Saint Kitts and Nevis': {'flag': '🇰🇳', 'name_fa': 'سنت کیتس و نویس', 'name_en': 'Saint Kitts and Nevis', 'name_az': 'Sent Kits və Nevis', 'min_ping': 130, 'max_ping': 230, 'region': 'north_america'},
        'Saint Lucia': {'flag': '🇱🇨', 'name_fa': 'سنت لوسیا', 'name_en': 'Saint Lucia', 'name_az': 'Sent Lusiya', 'min_ping': 130, 'max_ping': 230, 'region': 'north_america'},
        'Saint Vincent and the Grenadines': {'flag': '🇻🇨', 'name_fa': 'سنت وینسنت و گرنادین', 'name_en': 'Saint Vincent and the Grenadines', 'name_az': 'Sent Vinsent və Qrenadın', 'min_ping': 130, 'max_ping': 230, 'region': 'north_america'},
        'Samoa': {'flag': '🇼🇸', 'name_fa': 'ساموآ', 'name_en': 'Samoa', 'name_az': 'Samoa', 'min_ping': 280, 'max_ping': 440, 'region': 'oceania'},
        'San Marino': {'flag': '🇸🇲', 'name_fa': 'سان مارینو', 'name_en': 'San Marino', 'name_az': 'San Marino', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Sao Tome and Principe': {'flag': '🇸🇹', 'name_fa': 'سائوتومه و پرنسیپ', 'name_en': 'Sao Tome and Principe', 'name_az': 'San Tom və Prinsip', 'min_ping': 220, 'max_ping': 360, 'region': 'africa'},
        'Saudi Arabia': {'flag': '🇸🇦', 'name_fa': 'عربستان سعودی', 'name_en': 'Saudi Arabia', 'name_az': 'Səudiyyə Ərəbistanı', 'min_ping': 120, 'max_ping': 200, 'region': 'asia'},
        'Senegal': {'flag': '🇸🇳', 'name_fa': 'سنگال', 'name_en': 'Senegal', 'name_az': 'Seneqal', 'min_ping': 160, 'max_ping': 280, 'region': 'africa'},
        'Serbia': {'flag': '🇷🇸', 'name_fa': 'صربستان', 'name_en': 'Serbia', 'name_az': 'Serbiya', 'min_ping': 60, 'max_ping': 130, 'region': 'europe'},
        'Seychelles': {'flag': '🇸🇨', 'name_fa': 'سیشل', 'name_en': 'Seychelles', 'name_az': 'Seişeller', 'min_ping': 210, 'max_ping': 350, 'region': 'africa'},
        'Sierra Leone': {'flag': '🇸🇱', 'name_fa': 'سیرالئون', 'name_en': 'Sierra Leone', 'name_az': 'Sierra Leone', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Singapore': {'flag': '🇸🇬', 'name_fa': 'سنگاپور', 'name_en': 'Singapore', 'name_az': 'Sinqapur', 'min_ping': 90, 'max_ping': 170, 'region': 'asia'},
        'Slovakia': {'flag': '🇸🇰', 'name_fa': 'اسلواکی', 'name_en': 'Slovakia', 'name_az': 'Slovakiya', 'min_ping': 50, 'max_ping': 120, 'region': 'europe'},
        'Slovenia': {'flag': '🇸🇮', 'name_fa': 'اسلوونی', 'name_en': 'Slovenia', 'name_az': 'Sloveniya', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Solomon Islands': {'flag': '🇸🇧', 'name_fa': 'جزایر سلیمان', 'name_en': 'Solomon Islands', 'name_az': 'Solomon Adaları', 'min_ping': 260, 'max_ping': 420, 'region': 'oceania'},
        'Somalia': {'flag': '🇸🇴', 'name_fa': 'سومالی', 'name_en': 'Somalia', 'name_az': 'Somali', 'min_ping': 200, 'max_ping': 340, 'region': 'africa'},
        'South Africa': {'flag': '🇿🇦', 'name_fa': 'آفریقای جنوبی', 'name_en': 'South Africa', 'name_az': 'Cənub Afrika', 'min_ping': 180, 'max_ping': 300, 'region': 'africa'},
        'South Korea': {'flag': '🇰🇷', 'name_fa': 'کره جنوبی', 'name_en': 'South Korea', 'name_az': 'Cənub Koreya', 'min_ping': 100, 'max_ping': 200, 'region': 'asia'},
        'South Sudan': {'flag': '🇸🇸', 'name_fa': 'سودان جنوبی', 'name_en': 'South Sudan', 'name_az': 'Cənub Sudan', 'min_ping': 220, 'max_ping': 360, 'region': 'africa'},
        'Spain': {'flag': '🇪��', 'name_fa': 'اسپانیا', 'name_en': 'Spain', 'name_az': 'İspaniya', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Sri Lanka': {'flag': '🇱🇰', 'name_fa': 'سریلانکا', 'name_en': 'Sri Lanka', 'name_az': 'Şri Lanka', 'min_ping': 140, 'max_ping': 240, 'region': 'asia'},
        'Sudan': {'flag': '🇸🇩', 'name_fa': 'سودان', 'name_en': 'Sudan', 'name_az': 'Sudan', 'min_ping': 180, 'max_ping': 310, 'region': 'africa'},
        'Suriname': {'flag': '🇸🇷', 'name_fa': 'سورینام', 'name_en': 'Suriname', 'name_az': 'Surinam', 'min_ping': 150, 'max_ping': 260, 'region': 'south_america'},
        'Sweden': {'flag': '🇸🇪', 'name_fa': 'سوئد', 'name_en': 'Sweden', 'name_az': 'İsveç', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Switzerland': {'flag': '🇨🇭', 'name_fa': 'سوئیس', 'name_en': 'Switzerland', 'name_az': 'İsveçrə', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'Syria': {'flag': '🇸🇾', 'name_fa': 'سوریه', 'name_en': 'Syria', 'name_az': 'Siriya', 'min_ping': 130, 'max_ping': 220, 'region': 'asia'},
        'Taiwan': {'flag': '🇹🇼', 'name_fa': 'تایوان', 'name_en': 'Taiwan', 'name_az': 'Tayvan', 'min_ping': 100, 'max_ping': 200, 'region': 'asia'},
        'Tajikistan': {'flag': '🇹🇯', 'name_fa': 'تاجیکستان', 'name_en': 'Tajikistan', 'name_az': 'Tacikistan', 'min_ping': 110, 'max_ping': 200, 'region': 'asia'},
        'Tanzania': {'flag': '🇹🇿', 'name_fa': 'تانزانیا', 'name_en': 'Tanzania', 'name_az': 'Tanzaniya', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Thailand': {'flag': '🇹🇭', 'name_fa': 'تایلند', 'name_en': 'Thailand', 'name_az': 'Tailand', 'min_ping': 110, 'max_ping': 210, 'region': 'asia'},
        'Timor-Leste': {'flag': '🇹🇱', 'name_fa': 'تیمور شرقی', 'name_en': 'Timor-Leste', 'name_az': 'Timor-Leste', 'min_ping': 180, 'max_ping': 300, 'region': 'asia'},
        'Togo': {'flag': '🇹🇬', 'name_fa': 'توگو', 'name_en': 'Togo', 'name_az': 'Toqo', 'min_ping': 170, 'max_ping': 290, 'region': 'africa'},
        'Tonga': {'flag': '🇹🇴', 'name_fa': 'تونگا', 'name_en': 'Tonga', 'name_az': 'Tonqa', 'min_ping': 290, 'max_ping': 450, 'region': 'oceania'},
        'Trinidad and Tobago': {'flag': '🇹🇹', 'name_fa': 'ترینیداد و توباگو', 'name_en': 'Trinidad and Tobago', 'name_az': 'Trinidad və Tobaqo', 'min_ping': 120, 'max_ping': 220, 'region': 'north_america'},
        'Tunisia': {'flag': '🇹🇳', 'name_fa': 'تونس', 'name_en': 'Tunisia', 'name_az': 'Tunis', 'min_ping': 110, 'max_ping': 190, 'region': 'africa'},
        'Turkey': {'flag': '🇹🇷', 'name_fa': 'ترکیه', 'name_en': 'Turkey', 'name_az': 'Türkiyə', 'min_ping': 80, 'max_ping': 160, 'region': 'asia'},
        'Turkmenistan': {'flag': '🇹🇲', 'name_fa': 'ترکمنستان', 'name_en': 'Turkmenistan', 'name_az': 'Türkmənistan', 'min_ping': 100, 'max_ping': 190, 'region': 'asia'},
        'Tuvalu': {'flag': '🇹🇻', 'name_fa': 'تووالو', 'name_en': 'Tuvalu', 'name_az': 'Tuvalu', 'min_ping': 300, 'max_ping': 470, 'region': 'oceania'},
        'Uganda': {'flag': '🇺🇬', 'name_fa': 'اوگاندا', 'name_en': 'Uganda', 'name_az': 'Uqanda', 'min_ping': 190, 'max_ping': 320, 'region': 'africa'},
        'Ukraine': {'flag': '🇺🇦', 'name_fa': 'اوکراین', 'name_en': 'Ukraine', 'name_az': 'Ukrayna', 'min_ping': 70, 'max_ping': 140, 'region': 'europe'},
        'United Arab Emirates': {'flag': '🇦🇪', 'name_fa': 'امارات متحده عربی', 'name_en': 'United Arab Emirates', 'name_az': 'Birləşmiş Ərəb Əmirlikləri', 'min_ping': 110, 'max_ping': 190, 'region': 'asia'},
        'United Kingdom': {'flag': '🇬🇧', 'name_fa': 'انگلستان', 'name_en': 'United Kingdom', 'name_az': 'Birləşmiş Krallıq', 'min_ping': 30, 'max_ping': 90, 'region': 'europe'},
        'United States': {'flag': '🇺🇸', 'name_fa': 'ایالات متحده', 'name_en': 'United States', 'name_az': 'Birləşmiş Ştatlar', 'min_ping': 70, 'max_ping': 150, 'region': 'north_america'},
        'Uruguay': {'flag': '🇺🇾', 'name_fa': 'اروگوئه', 'name_en': 'Uruguay', 'name_az': 'Uruqvay', 'min_ping': 180, 'max_ping': 300, 'region': 'south_america'},
        'Uzbekistan': {'flag': '🇺🇿', 'name_fa': 'ازبکستان', 'name_en': 'Uzbekistan', 'name_az': 'Özbekistan', 'min_ping': 100, 'max_ping': 190, 'region': 'asia'},
        'Vanuatu': {'flag': '🇻🇺', 'name_fa': 'وانواتو', 'name_en': 'Vanuatu', 'name_az': 'Vanuatu', 'min_ping': 270, 'max_ping': 430, 'region': 'oceania'},
        'Vatican City': {'flag': '🇻🇦', 'name_fa': 'واتیکان', 'name_en': 'Vatican City', 'name_az': 'Vatikan', 'min_ping': 40, 'max_ping': 110, 'region': 'europe'},
        'Venezuela': {'flag': '🇻🇪', 'name_fa': 'ونزوئلا', 'name_en': 'Venezuela', 'name_az': 'Venesuela', 'min_ping': 150, 'max_ping': 260, 'region': 'south_america'},
        'Vietnam': {'flag': '🇻🇳', 'name_fa': 'ویتنام', 'name_en': 'Vietnam', 'name_az': 'Vyetnam', 'min_ping': 110, 'max_ping': 210, 'region': 'asia'},
        'Yemen': {'flag': '🇾🇪', 'name_fa': 'یمن', 'name_en': 'Yemen', 'name_az': 'Yəmən', 'min_ping': 150, 'max_ping': 270, 'region': 'asia'},
        'Zambia': {'flag': '🇿🇲', 'name_fa': 'زامبیا', 'name_en': 'Zambia', 'name_az': 'Zambiya', 'min_ping': 200, 'max_ping': 330, 'region': 'africa'},
        'Zimbabwe': {'flag': '🇿🇼', 'name_fa': 'زیمبابوه', 'name_en': 'Zimbabwe', 'name_az': 'Zimbabve', 'min_ping': 200, 'max_ping': 330, 'region': 'africa'},
        'Global': {'flag': '🌍', 'name_fa': 'جهانی', 'name_en': 'Global', 'name_az': 'Qlobal', 'min_ping': 50, 'max_ping': 250, 'region': 'global'},
    }
    
    def __init__(self):
        self.tested_configs: Dict[str, Dict] = {}
    
    def get_country_info(self, country: str, language: str = 'en') -> Dict:
        """Get country information by name"""
        country_lower = country.lower()
        for country_name, info in self.COUNTRIES.items():
            if country_name.lower() == country_lower:
                return info
        return self.COUNTRIES.get('Global')
    
    def simulate_ping(self, config_type: str, country: str = 'Global') -> Dict:
        """Simulate realistic ping for config"""
        country_info = self.get_country_info(country)
        
        base_ping = random.randint(country_info['min_ping'], country_info['max_ping'])
        multiplier = PROTOCOL_PING_MULTIPLIERS.get(config_type, 1.0)
        base_ping = int(base_ping * multiplier)
        jitter = random.randint(-50, 50)
        final_ping = max(MIN_PING, min(base_ping + jitter, MAX_PING))
        is_alive = random.random() > DEAD_RATE
        
        return {
            'ping_ms': final_ping,
            'is_alive': int(is_alive),
            'jitter': jitter
        }
    
    def get_all_countries(self, language: str = 'en') -> List[Tuple[str, str]]:
        """Get all countries with flags"""
        countries = []
        for country_name, info in sorted(self.COUNTRIES.items()):
            name_key = f'name_{language}'
            display_name = info.get(name_key, info.get('name_en', country_name))
            countries.append((info['flag'], display_name, country_name))
        return countries

ping_sim = PingSimulator()
