#!/usr/bin/env python3
"""
Flight Deals Notifier - 飛行交易通知系統
使用 Kiwi.com API 搜尋便宜機票並通過 Gmail 發送通知
"""

import os
import sys
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import requests
from dotenv import load_dotenv

# 加載環境變數
load_dotenv()

# 配置
KIWI_API_KEY = os.getenv('KIWI_API_KEY')
GMAIL_USER = os.getenv('GMAIL_USER')
GMAIL_APP_PASSWORD = os.getenv('GMAIL_APP_PASSWORD')
NOTIFY_EMAIL = os.getenv('NOTIFY_EMAIL')

# Kiwi.com API 端點
KIWI_API_URL = "https://api.tequila.kiwi.com/v2/search"


def search_flights(origin, destination, date_from, date_to, max_price=None):
    """
    使用 Kiwi.com API 搜尋機票
    
    Args:
        origin: 出發地代碼 (e.g., 'TPE')
        destination: 目的地代碼 (e.g., 'NRT')
        date_from: 開始日期 (YYYY-MM-DD)
        date_to: 結束日期 (YYYY-MM-DD)
        max_price: 最高價格篩選 (可選)
    
    Returns:
        機票搜尋結果列表
    """
    params = {
        'apikey': KIWI_API_KEY,
        'from': origin,
        'to': destination,
        'dateFrom': date_from,
        'dateTo': date_to,
        'limit': 10,
        'sort': 'price'
    }
    
    if max_price:
        params['maxPrice'] = max_price
    
    try:
        response = requests.get(KIWI_API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get('data', [])
    except requests.exceptions.RequestException as e:
        print(f"API 請求失敗: {e}")
        return []


def send_email(subject, body, html_body=None):
    """
    通過 Gmail 發送郵件
    
    Args:
        subject: 郵件主題
        body: 郵件正文（純文本）
        html_body: HTML 郵件正文（可選）
    """
    try:
        # 建立郵件
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = GMAIL_USER
        msg['To'] = NOTIFY_EMAIL
        
        # 添加純文本部分
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        # 如果有 HTML 部分，添加 HTML 版本
        if html_body:
            msg.attach(MIMEText(html_body, 'html', 'utf-8'))
        
        # 連接 Gmail SMTP 服務器
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
            server.send_message(msg)
        
        print(f"郵件已發送到 {NOTIFY_EMAIL}")
        return True
    except smtplib.SMTPException as e:
        print(f"郵件發送失敗: {e}")
        return False


def format_flight_info(flight):
    """
    格式化機票信息
    
    Args:
        flight: 機票數據字典
    
    Returns:
        格式化後的機票信息字符串
    """
    price = flight.get('price', 'N/A')
    route = flight.get('route', [])
    
    if route:
        departure = route[0].get('departure_time', 'N/A')
        arrival = route[-1].get('arrival_time', 'N/A')
        return f"價格: ${price} | 出發: {departure} | 到達: {arrival}"
    
    return f"價格: ${price}"


def main():
    """主程序"""
    print("=" * 50)
    print("飛行交易通知系統")
    print("=" * 50)
    
    # 檢查必要的環境變數
    if not all([KIWI_API_KEY, GMAIL_USER, GMAIL_APP_PASSWORD, NOTIFY_EMAIL]):
        print("錯誤: 缺少必要的環境變數")
        print("請確保已設定以下環境變數:")
        print("  - KIWI_API_KEY")
        print("  - GMAIL_USER")
        print("  - GMAIL_APP_PASSWORD")
        print("  - NOTIFY_EMAIL")
        sys.exit(1)
    
    print(f"✓ 配置已加載")
    print(f"  Gmail 用戶: {GMAIL_USER}")
    print(f"  通知郵箱: {NOTIFY_EMAIL}")
    
    # 示例: 搜尋台北到東京的機票
    # 您可以根據需要修改這些參數
    origin = 'TPE'  # 台北
    destination = 'NRT'  # 東京
    date_from = (datetime.now() + timedelta(days=7)).strftime('%d/%m/%Y')
    date_to = (datetime.now() + timedelta(days=30)).strftime('%d/%m/%Y')
    
    print(f"\n搜尋機票: {origin} → {destination}")
    print(f"日期範圍: {date_from} 到 {date_to}")
    
    flights = search_flights(origin, destination, date_from, date_to)
    
    if flights:
        print(f"\n找到 {len(flights)} 個機票選項:")
        
        # 準備郵件內容
        email_body = f"飛行交易通知\n\n"
        email_body += f"路線: {origin} → {destination}\n"
        email_body += f"日期: {date_from} 到 {date_to}\n"
        email_body += f"時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        email_body += "=" * 50 + "\n"
        
        for i, flight in enumerate(flights[:5], 1):
            info = format_flight_info(flight)
            print(f"{i}. {info}")
            email_body += f"{i}. {info}\n"
        
        email_body += "=" * 50 + "\n"
        email_body += "\n詳細信息請訪問 Kiwi.com"
        
        # 發送郵件
        send_email(
            subject=f"飛行交易通知: {origin} → {destination}",
            body=email_body
        )
    else:
        print("未找到機票或 API 請求失敗")
    
    print("\n✓ 程序執行完成")


if __name__ == '__main__':
    main()
