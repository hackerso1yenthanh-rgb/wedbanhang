"""
Module scraping sản phẩm từ các website thương mại điện tử
Hỗ trợ: Shopee, Lazada, Tiki, Sendo, website tổng quát
"""

import requests
from bs4 import BeautifulSoup
import re
import os
from datetime import datetime
from urllib.parse import urlparse, urljoin
import json


class ProductScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
        }
    
    def scrape_product(self, url):
        """
        Scrape thông tin sản phẩm từ URL
        Returns: dict với các thông tin sản phẩm
        """
        try:
            # Xác định loại website
            domain = urlparse(url).netloc.lower()
            
            if 'shopee' in domain:
                return self._scrape_shopee(url)
            elif 'lazada' in domain:
                return self._scrape_lazada(url)
            elif 'tiki' in domain:
                return self._scrape_tiki(url)
            elif 'sendo' in domain:
                return self._scrape_sendo(url)
            else:
                return self._scrape_generic(url)
                
        except Exception as e:
            return {'error': f'Lỗi khi scrape: {str(e)}'}
    
    def _scrape_generic(self, url):
        """Scrape website tổng quát sử dụng các selector phổ biến"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Tìm tên sản phẩm
            name = self._find_product_name(soup)
            
            # Tìm giá
            price = self._find_price(soup)
            
            # Tìm mô tả
            description = self._find_description(soup)
            
            # Tìm hình ảnh
            images = self._find_images(soup, url)
            
            return {
                'name': name or 'Sản phẩm từ ' + urlparse(url).netloc,
                'description': description or '',
                'price': price or 0,
                'images': images,
                'source_url': url
            }
            
        except Exception as e:
            return {'error': f'Không thể scrape website này: {str(e)}'}
    
    def _find_product_name(self, soup):
        """Tìm tên sản phẩm với nhiều selector"""
        selectors = [
            'h1',
            '.product-name',
            '.product-title', 
            '[itemprop="name"]',
            '.product_title',
            '#product-title',
            '.pdp-product-title',
            '.title'
        ]
        
        for selector in selectors:
            elem = soup.select_one(selector)
            if elem and elem.get_text(strip=True):
                return elem.get_text(strip=True)
        
        # Fallback: tìm h1 đầu tiên
        h1 = soup.find('h1')
        if h1:
            return h1.get_text(strip=True)
        
        return None
    
    def _find_price(self, soup):
        """Tìm giá sản phẩm"""
        # Patterns để tìm giá
        price_patterns = [
            r'(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?)\s*[₫đvnd]',
            r'[₫đ]\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?)',
        ]
        
        selectors = [
            '.product-price',
            '.price',
            '[itemprop="price"]',
            '.product_price',
            '#product-price',
            '.pdp-price',
            '.current-price',
            '.sale-price'
        ]
        
        # Thử tìm trong các selector
        for selector in selectors:
            elem = soup.select_one(selector)
            if elem:
                text = elem.get_text()
                for pattern in price_patterns:
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        price_str = match.group(1).replace('.', '').replace(',', '')
                        try:
                            return float(price_str)
                        except (ValueError, TypeError):
                            pass
        
        # Tìm trong toàn bộ text
        text = soup.get_text()
        for pattern in price_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                price_str = match.group(1).replace('.', '').replace(',', '')
                try:
                    price = float(price_str)
                    if 1000 <= price <= 1000000000:  # Giá hợp lý
                        return price
                except (ValueError, TypeError):
                    pass
        
        return 0
    
    def _find_description(self, soup):
        """Tìm mô tả sản phẩm"""
        selectors = [
            '.product-description',
            '[itemprop="description"]',
            '.description',
            '.product-detail',
            '#product-description',
            '.pdp-description',
            '.product-content'
        ]
        
        for selector in selectors:
            elem = soup.select_one(selector)
            if elem:
                # Lấy text, giới hạn 500 ký tự
                text = elem.get_text(strip=True)
                return text[:500] if len(text) > 500 else text
        
        return ''
    
    def _find_images(self, soup, base_url):
        """Tìm các hình ảnh sản phẩm"""
        images = []
        
        # Tìm hình ảnh chính
        selectors = [
            '.product-image img',
            '.product-gallery img',
            '[itemprop="image"]',
            '.main-image img',
            '#product-image img',
            '.pdp-image img',
            '.gallery-image img'
        ]
        
        for selector in selectors:
            imgs = soup.select(selector)
            for img in imgs[:5]:  # Lấy tối đa 5 ảnh
                src = img.get('src') or img.get('data-src') or img.get('data-lazy')
                if src:
                    # Chuyển sang URL đầy đủ
                    if not src.startswith('http'):
                        src = urljoin(base_url, src)
                    
                    # Bỏ qua placeholder và icon nhỏ
                    if 'placeholder' not in src.lower() and 'icon' not in src.lower():
                        images.append(src)
        
        # Nếu không tìm thấy, tìm tất cả img
        if not images:
            all_imgs = soup.find_all('img', limit=10)
            for img in all_imgs:
                src = img.get('src') or img.get('data-src')
                if src and not src.startswith('data:'):
                    if not src.startswith('http'):
                        src = urljoin(base_url, src)
                    images.append(src)
        
        return list(set(images))[:5]  # Loại bỏ trùng, lấy 5 ảnh
    
    def download_image(self, image_url, save_folder='static/images'):
        """Download hình ảnh và lưu vào thư mục"""
        try:
            response = requests.get(image_url, headers=self.headers, timeout=10, stream=True)
            response.raise_for_status()
            
            # Tạo tên file
            ext = os.path.splitext(urlparse(image_url).path)[1] or '.jpg'
            if ext not in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                ext = '.jpg'
            
            filename = f"imported_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.urandom(4).hex()}{ext}"
            filepath = os.path.join(save_folder, filename)
            
            # Lưu file
            os.makedirs(save_folder, exist_ok=True)
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return filename
            
        except Exception as e:
            print(f"Lỗi download ảnh {image_url}: {e}")
            return None
    
    def _scrape_shopee(self, url):
        """Scrape Shopee (API based)"""
        # Shopee dùng API động, cần xử lý đặc biệt
        return self._scrape_generic(url)
    
    def _scrape_lazada(self, url):
        """Scrape Lazada"""
        return self._scrape_generic(url)
    
    def _scrape_tiki(self, url):
        """Scrape Tiki"""
        return self._scrape_generic(url)
    
    def _scrape_sendo(self, url):
        """Scrape Sendo"""
        return self._scrape_generic(url)


# Test function
if __name__ == '__main__':
    scraper = ProductScraper()
    
    # Test URL
    test_url = input("Nhập URL sản phẩm để test: ")
    result = scraper.scrape_product(test_url)
    
    print("\n=== KẾT QUẢ SCRAPE ===")
    print(json.dumps(result, indent=2, ensure_ascii=False))
