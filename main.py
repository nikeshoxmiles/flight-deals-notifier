#!/usr/bin/env python3
"""
Flight Deals Notifier - 使用 Amadeus API
自動搜尋便宜機票並通過 Gmail 發送通知
"""

import os
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import json
import logging

# 配置日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AmadeusFlightSearcher:
    """使用 Amadeus API 搜尋機票"""
    
    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret
        self.access_token = None
        self.base_url = "https://test.api.amadeus.com"
        self.authenticate()
    
    def authenticate(self):
        """獲取 Amadeus API 訪問令牌"""
        try:
            auth_url = f"{self.base_url}/v1/security/oauth2/token"
            payload = {
                "grant_type": "client_credentials",
                "client_id": self.api_key,
                "client_secret": self.api_secret
            }
            response = requests.post(auth_url, data=payload, timeout=10)
            response.raise_for_status()
            self.access_token = response.json()["access_token"]
            logger.info("✓ Amadeus API 認證成功")
        except Exception as e:
            logger.error(f"✗ Amadeus API 認證失敗: {e}")
            raise
    
    def search_flights(self, origin, destination, departure_date, max_price=None):
        """
        搜尋機票
        
        Args:
            origin: 出發地代碼 (例如: TPE)
            destination: 目的地代碼 (例如: NRT)
            departure_date: 出發日期 (格式: YYYY-MM-DD)
            max_price: 最高價格篩選 (可選)
        
        Returns:
            機票列表
        """
        try:
            search_url = f"{self.base_url}/v2/shopping/flight-offers"
            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }
            params = {
                "originLocationCode": origin,
                "destinationLocationCode": destination,
                "departureDate": departure_date,
                "adults": "1",
                "max": "10"
            }
            
            response = requests.get(search_url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            flights = response.json().get("data", [])
            
            # 篩選價格
            if max_price:
                flights = [f for f in flights if float(f["price"]["total"]) <= max_price]
            
            logger.info(f"✓ 找到 {len(flights)} 個航班")
            return flights
        
        except Exception as e:
            logger.error(f"✗ 搜尋機票失敗: {e}")
            return []

class EmailNotifier:
    """通過 Gmail 發送郵件通知"""
    
    def __init__(self, gmail_user, gmail_password):
        self.gmail_user = gmail_user
        self.gmail_password = gmail_password
    
    def send_flight_alert(self, recipient_email, flights, origin, destination):
        """
        發送機票通知郵件
        
        Args:
            recipient_email: 收件人郵箱
            flights: 機票列表
            origin: 出發地
            destination: 目的地
        """
        try:
            if not flights:
                logger.info("沒有便宜機票，跳過發送郵件")
                return
            
            # 構建郵件內容
            subject = f"✈️ 找到便宜機票！{origin} → {destination}"
            
            html_content = self._build_html_content(flights, origin, destination)
            
            # 發送郵件
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.gmail_user
            msg["To"] = recipient_email
            
            msg.attach(MIMEText(html_content, "html"))
            
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.gmail_user, self.gmail_password)
                server.sendmail(self.gmail_user, recipient_email, msg.as_string())
            
            logger.info(f"✓ 郵件已發送到 {recipient_email}")
        
        except Exception as e:
            logger.error(f"✗ 發送郵件失敗: {e}")
    
    def _build_html_content(self, flights, origin, destination):
        """構建 HTML 郵件內容"""
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .container {{ max-width: 600px; margin: 0 auto; }}
                .header {{ background-color: #2c3e50; color: white; padding: 20px; text-align: center; }}
                .flight {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
                .price {{ color: #27ae60; font-size: 24px; font-weight: bold; }}
                .footer {{ color: #7f8c8d; font-size: 12px; margin-top: 20px; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✈️ 便宜機票提醒</h1>
                    <p>找到了從 <strong>{origin}</strong> 到 <strong>{destination}</strong> 的便宜機票！</p>
                </div>
        """
        
        for i, flight in enumerate(flights[:5], 1):  # 只顯示前 5 個
            price = flight["price"]["total"]
            departure = flight["itineraries"][0]["segments"][0]["departure"]["at"]
            arrival = flight["itineraries"][0]["segments"][-1]["arrival"]["at"]
            airline = flight["validatingAirlineCodes"][0]
            
            html += f"""
                <div class="flight">
                    <h3>航班 #{i}</h3>
                    <p><strong>航空公司:</strong> {airline}</p>
                    <p><strong>出發時間:</strong> {departure}</p>
                    <p><strong>到達時間:</strong> {arrival}</p>
                    <p class="price">¥ {price}</p>
                </div>
            """
        
        html += f"""
                <div class="footer">
                    <p>發送時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p>Flight Deals Notifier</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html

def main():
    """主程序"""
    logger.info("=" * 50)
    logger.info("飛行交易通知系統 - 開始運行")
    logger.info("=" * 50)
    
    # 讀取環境變數
    amadeus_key = os.getenv("AMADEUS_API_KEY")
    amadeus_secret = os.getenv("AMADEUS_API_SECRET")
    gmail_user = os.getenv("GMAIL_USER")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    notify_email = os.getenv("NOTIFY_EMAIL")
    
    # 驗證必要的環境變數
    if not all([amadeus_key, amadeus_secret, gmail_user, gmail_password, notify_email]):
        logger.error("✗ 缺少必要的環境變數")
        logger.error("請設置: AMADEUS_API_KEY, AMADEUS_API_SECRET, GMAIL_USER, GMAIL_APP_PASSWORD, NOTIFY_EMAIL")
        return
    
    try:
        # 初始化搜尋器
        searcher = AmadeusFlightSearcher(amadeus_key, amadeus_secret)
        notifier = EmailNotifier(gmail_user, gmail_password)
        
        # 搜尋參數（可自定義）
        origin = os.getenv("FLIGHT_ORIGIN", "TPE")  # 台北
        destination = os.getenv("FLIGHT_DESTINATION", "NRT")  # 東京
        departure_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        max_price = float(os.getenv("MAX_PRICE", "10000"))
        
        logger.info(f"搜尋參數: {origin} → {destination}, 日期: {departure_date}, 最高價格: ¥{max_price}")
        
        # 搜尋機票
        flights = searcher.search_flights(origin, destination, departure_date, max_price)
        
        # 發送通知
        if flights:
            notifier.send_flight_alert(notify_email, flights, origin, destination)
            logger.info(f"✓ 找到 {len(flights)} 個便宜航班")
        else:
            logger.info("沒有找到符合條件的便宜機票")
        
        logger.info("=" * 50)
        logger.info("運行完成")
        logger.info("=" * 50)
    
    except Exception as e:
        logger.error(f"✗ 程序執行出錯: {e}")
        raise

if __name__ == "__main__":
    main()
