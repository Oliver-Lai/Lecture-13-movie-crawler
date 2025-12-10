"""
電影爬蟲程式
從 https://ssr1.scrape.center/ 爬取電影資訊並儲存為 CSV 檔案
"""

import requests
from bs4 import BeautifulSoup
import csv
import time
import sys


def get_page_url(page_num):
    """
    建構分頁 URL
    
    Args:
        page_num (int): 頁碼 (1-based)
        
    Returns:
        str: 完整的頁面 URL
    """
    return f"https://ssr1.scrape.center/page/{page_num}"


def fetch_page(url):
    """
    取得網頁 HTML 內容
    
    Args:
        url (str): 目標網址
        
    Returns:
        str: HTML 內容，失敗時回傳 None
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # 檢查 HTTP 錯誤
        return response.text
    except requests.exceptions.Timeout:
        print(f"錯誤: 請求 {url} 逾時")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"錯誤: HTTP 錯誤 {e.response.status_code} - {url}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"錯誤: 無法取得頁面 {url} - {e}")
        return None


def extract_movie_name(movie_element):
    """
    從電影元素中提取電影名稱
    
    Args:
        movie_element: BeautifulSoup 電影元素
        
    Returns:
        str: 電影名稱，失敗時回傳空字串
    """
    try:
        # 尋找電影名稱 - 在 h2 標籤中
        name_element = movie_element.select_one('a.name h2, h2')
        if name_element:
            return name_element.get_text(strip=True)
        return ""
    except Exception as e:
        print(f"警告: 無法提取電影名稱 - {e}")
        return ""


def extract_image_url(movie_element):
    """
    從電影元素中提取圖片 URL
    
    Args:
        movie_element: BeautifulSoup 電影元素
        
    Returns:
        str: 圖片 URL，失敗時回傳空字串
    """
    try:
        # 尋找圖片標籤 - class 為 cover
        img_element = movie_element.select_one('img.cover')
        if img_element:
            # 取得 src 屬性
            img_url = img_element.get('src', '')
            return img_url
        return ""
    except Exception as e:
        print(f"警告: 無法提取圖片 URL - {e}")
        return ""


def extract_rating(movie_element):
    """
    從電影元素中提取評分
    
    Args:
        movie_element: BeautifulSoup 電影元素
        
    Returns:
        str: 評分，沒有評分時回傳空字串
    """
    try:
        # 尋找評分元素 - p 標籤，class 為 score
        rating_element = movie_element.select_one('p.score')
        if rating_element:
            rating_text = rating_element.get_text(strip=True)
            return rating_text
        return ""
    except Exception as e:
        print(f"警告: 無法提取評分 - {e}")
        return ""


def extract_genres(movie_element):
    """
    從電影元素中提取類型
    
    Args:
        movie_element: BeautifulSoup 電影元素
        
    Returns:
        str: 電影類型（以空格分隔），失敗時回傳空字串
    """
    try:
        # 尋找類型元素 - div.categories 內的所有按鈕
        categories_div = movie_element.select_one('div.categories')
        if categories_div:
            # 取得所有 button 元素的文字
            genre_buttons = categories_div.select('button.category')
            genres = [btn.get_text(strip=True) for btn in genre_buttons]
            return ' '.join(genres)
        return ""
    except Exception as e:
        print(f"警告: 無法提取類型 - {e}")
        return ""


def parse_movie(movie_element):
    """
    解析單一電影元素，提取所有資訊
    
    Args:
        movie_element: BeautifulSoup 電影元素
        
    Returns:
        dict: 包含電影資訊的字典，失敗時回傳 None
    """
    try:
        movie_data = {
            'name': extract_movie_name(movie_element),
            'image_url': extract_image_url(movie_element),
            'rating': extract_rating(movie_element),
            'genres': extract_genres(movie_element)
        }
        
        # 檢查是否至少有電影名稱
        if movie_data['name']:
            return movie_data
        else:
            return None
    except Exception as e:
        print(f"警告: 解析電影時發生錯誤 - {e}")
        return None


def extract_movies(html):
    """
    從 HTML 頁面中提取所有電影資訊
    
    Args:
        html (str): HTML 內容
        
    Returns:
        list: 電影資訊字典的列表
    """
    movies = []
    
    try:
        soup = BeautifulSoup(html, 'lxml')
        
        # 尋找所有電影元素 - class 同時包含 el-card 和 item
        movie_elements = soup.select('.el-card.item')
        
        for element in movie_elements:
            movie = parse_movie(element)
            if movie:
                movies.append(movie)
    except Exception as e:
        print(f"錯誤: 解析 HTML 時發生錯誤 - {e}")
    
    return movies


def export_to_csv(movies, filename='movie.csv'):
    """
    將電影資料匯出為 CSV 檔案
    
    Args:
        movies (list): 電影資訊字典的列表
        filename (str): 輸出檔案名稱，預設為 'movie.csv'
        
    Returns:
        bool: 成功回傳 True，失敗回傳 False
    """
    if not movies:
        print("錯誤: 沒有電影資料可以匯出")
        return False
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
            # 定義 CSV 欄位
            fieldnames = ['Movie Name', 'Image URL', 'Rating', 'Genres']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # 寫入標題列
            writer.writeheader()
            
            # 寫入每部電影的資料
            for movie in movies:
                writer.writerow({
                    'Movie Name': movie.get('name', ''),
                    'Image URL': movie.get('image_url', ''),
                    'Rating': movie.get('rating', ''),
                    'Genres': movie.get('genres', '')
                })
        
        print(f"✓ 成功匯出 {len(movies)} 部電影到 {filename}")
        return True
    except Exception as e:
        print(f"錯誤: 寫入 CSV 檔案時發生錯誤 - {e}")
        return False


def main():
    """
    主程式：爬取 10 頁電影資料並儲存為 CSV
    """
    print("開始爬取電影資料...")
    print("目標網站: https://ssr1.scrape.center/")
    print("=" * 50)
    
    all_movies = []
    total_pages = 10
    
    # 逐頁爬取
    for page_num in range(1, total_pages + 1):
        print(f"\n處理第 {page_num}/{total_pages} 頁...")
        
        # 建構 URL
        url = get_page_url(page_num)
        
        # 取得頁面內容
        html = fetch_page(url)
        
        if html is None:
            print(f"  ⚠ 跳過第 {page_num} 頁")
            continue
        
        # 提取電影資料
        movies = extract_movies(html)
        
        if movies:
            print(f"  ✓ 找到 {len(movies)} 部電影")
            all_movies.extend(movies)
        else:
            print(f"  ⚠ 第 {page_num} 頁沒有找到電影")
        
        # 延遲 1 秒，避免對伺服器造成負擔
        if page_num < total_pages:
            time.sleep(1)
    
    print("\n" + "=" * 50)
    print(f"爬取完成！共收集 {len(all_movies)} 部電影")
    
    # 匯出為 CSV
    if all_movies:
        export_to_csv(all_movies, 'movie.csv')
    else:
        print("錯誤: 沒有收集到任何電影資料")
        sys.exit(1)


if __name__ == '__main__':
    main()
