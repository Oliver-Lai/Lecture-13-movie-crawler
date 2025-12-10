# 電影爬蟲專案 Movie Scraper

這是一個從 [https://ssr1.scrape.center/](https://ssr1.scrape.center/) 爬取電影資訊的 Python 專案，能夠自動收集多個頁面的電影資料並匯出為 CSV 格式。

## 專案資訊

- **目標網站**: https://ssr1.scrape.center/
- **爬取頁數**: 10 頁
- **收集資料**: 約 100 部電影
- **輸出格式**: CSV (UTF-8 編碼)

## 系統需求

- Python 3.7 或更高版本
- 網際網路連線

## 安裝步驟

### 1. 安裝相依套件

```bash
pip install -r requirements.txt
```

或手動安裝：

```bash
pip install requests beautifulsoup4 lxml
```

### 2. 執行爬蟲程式

```bash
python main.py
```

## 輸出結果

程式執行完成後，會在當前目錄產生 `movie.csv` 檔案，包含以下欄位：

| 欄位名稱 | 說明 | 範例 |
|---------|------|------|
| Movie Name | 電影名稱（中英文） | 霸王别姬 - Farewell My Concubine |
| Image URL | 電影海報圖片網址 | https://p0.meituan.net/movie/... |
| Rating | 電影評分 | 9.5 |
| Genres | 電影類型 | 剧情 爱情 |

## 程式碼架構與說明

### 整體架構

程式採用模組化設計，分為以下幾個主要部分：

1. **頁面抓取模組**：負責發送 HTTP 請求並取得網頁內容
2. **資料解析模組**：負責從 HTML 中提取電影資訊
3. **CSV 匯出模組**：負責將資料儲存為 CSV 檔案
4. **主控制流程**：協調整個爬取過程

---

### 詳細程式碼說明

#### 1. 匯入必要的函式庫

```python
import requests
from bs4 import BeautifulSoup
import csv
import time
import sys
```

**說明**：
- `requests`：用於發送 HTTP 請求，獲取網頁內容
- `BeautifulSoup`：強大的 HTML 解析器，用於從網頁中提取資料
- `csv`：Python 內建的 CSV 處理模組
- `time`：用於在請求之間加入延遲，避免對伺服器造成過大負擔
- `sys`：用於程式異常結束時的錯誤處理

---

#### 2. 頁面 URL 建構函式

```python
def get_page_url(page_num):
    """
    建構分頁 URL
    
    Args:
        page_num (int): 頁碼 (1-based)
        
    Returns:
        str: 完整的頁面 URL
    """
    return f"https://ssr1.scrape.center/page/{page_num}"
```

**說明**：
- 使用 f-string 格式化字串，動態產生不同頁碼的 URL
- 例如：`get_page_url(1)` 會回傳 `https://ssr1.scrape.center/page/1`
- 這樣的設計讓我們可以輕鬆遍歷多個頁面

---

#### 3. 網頁內容抓取函式

```python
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
```

**說明**：
- **Headers 設定**：加入 `User-Agent` 模擬瀏覽器，避免被網站阻擋
- **Timeout 設定**：10 秒逾時限制，避免程式無限等待
- **錯誤處理**：
  - `Timeout`：處理連線逾時
  - `HTTPError`：處理 404、500 等 HTTP 錯誤
  - `RequestException`：處理其他網路相關錯誤
- **raise_for_status()**：如果狀態碼不是 2xx，會拋出 HTTPError 例外

---

#### 4. 電影名稱提取函式

```python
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
```

**說明**：
- **CSS 選擇器**：`'a.name h2, h2'` 表示選擇 `<a class="name">` 內的 `<h2>` 或直接選擇 `<h2>`
- **get_text(strip=True)**：取得文字內容並移除前後空白
- **錯誤處理**：如果提取失敗，印出警告並回傳空字串，不會中斷整個程式

---

#### 5. 圖片 URL 提取函式

```python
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
```

**說明**：
- **CSS 選擇器**：`'img.cover'` 選擇 class 為 `cover` 的 `<img>` 標籤
- **get('src', '')**：取得 `src` 屬性的值，如果不存在則回傳空字串
- 圖片 URL 已經是完整的網址（包含 `https://`），所以不需要額外處理

---

#### 6. 評分提取函式

```python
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
```

**說明**：
- **CSS 選擇器**：`'p.score'` 選擇 `<p class="score">` 標籤
- 評分通常顯示為數字（如 9.5），直接提取文字內容即可
- 某些電影可能沒有評分，這時會回傳空字串

---

#### 7. 電影類型提取函式

```python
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
```

**說明**：
- **兩層選擇**：先找到 `<div class="categories">`，再在其中找所有 `<button class="category">`
- **列表推導式**：`[btn.get_text(strip=True) for btn in genre_buttons]` 批次提取所有按鈕的文字
- **join() 方法**：用空格連接所有類型，例如 `['剧情', '爱情']` → `'剧情 爱情'`

---

#### 8. 電影資訊整合函式

```python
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
```

**說明**：
- **資料整合**：呼叫前面定義的所有提取函式，將結果組合成字典
- **字典結構**：使用鍵值對儲存電影資料，方便後續處理
- **驗證機制**：檢查是否有電影名稱，如果連名稱都沒有則視為無效資料
- 這個函式是資料提取的核心，將分散的提取邏輯整合在一起

---

#### 9. 頁面電影列表提取函式

```python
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
```

**說明**：
- **BeautifulSoup 初始化**：使用 `lxml` 解析器，速度快且容錯能力強
- **CSS 選擇器**：`'.el-card.item'` 選擇同時具有 `el-card` 和 `item` 這兩個 class 的元素
- **迴圈處理**：遍歷所有找到的電影元素，逐一解析
- **過濾無效資料**：只有成功解析的電影（`movie` 不為 `None`）才會加入列表

---

#### 10. CSV 匯出函式

```python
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
```

**說明**：
- **檔案開啟參數**：
  - `'w'`：寫入模式（會覆蓋舊檔案）
  - `newline=''`：避免 Windows 系統產生多餘的空白行
  - `encoding='utf-8-sig'`：UTF-8 with BOM 編碼，確保 Excel 能正確顯示中文
- **DictWriter**：專門處理字典格式的 CSV 寫入器
- **fieldnames**：定義 CSV 的欄位名稱和順序
- **writeheader()**：寫入標題列
- **get() 方法**：安全地取得字典值，如果鍵不存在則回傳空字串
- **with 語句**：確保檔案使用完畢後會自動關閉

---

#### 11. 主程式流程

```python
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
```

**說明**：
- **初始化**：建立空列表 `all_movies` 來儲存所有頁面的電影資料
- **range(1, total_pages + 1)**：產生 1 到 10 的數字序列
- **continue 語句**：如果某頁抓取失敗，跳過該頁繼續處理下一頁
- **extend() vs append()**：
  - `extend()`：將新列表的所有元素加入現有列表
  - `append()`：只會加入一個元素
- **time.sleep(1)**：每次請求之間暫停 1 秒，這是爬蟲的禮貌，避免對伺服器造成過大負擔
- **最後一頁不延遲**：透過 `if page_num < total_pages` 判斷，提升效率
- **sys.exit(1)**：如果沒有收集到任何資料，以錯誤狀態碼結束程式
- **if __name__ == '__main__'**：確保只有直接執行此檔案時才會執行 `main()`，如果被其他程式匯入則不會執行

---

## 網頁結構分析

目標網站的 HTML 結構如下：

```html
<div class="el-card item">
  <div class="el-card__body">
    <a href="/detail/1">
      <img class="cover" src="電影海報URL"/>
    </a>
    <a class="name" href="/detail/1">
      <h2>霸王别姬 - Farewell My Concubine</h2>
    </a>
    <div class="categories">
      <button class="category">剧情</button>
      <button class="category">爱情</button>
    </div>
    <p class="score">9.5</p>
  </div>
</div>
```

### 關鍵選擇器說明

| 元素 | CSS 選擇器 | 說明 |
|-----|-----------|------|
| 電影卡片 | `.el-card.item` | 每部電影的容器 |
| 電影名稱 | `a.name h2` 或 `h2` | 標題標籤 |
| 海報圖片 | `img.cover` | 電影封面 |
| 評分 | `p.score` | 評分段落 |
| 類型 | `div.categories button.category` | 類型按鈕 |

---

## 程式執行流程圖

```
開始
  ↓
初始化變數（all_movies = []）
  ↓
迴圈：遍歷第 1-10 頁
  ↓
  建構頁面 URL
    ↓
  發送 HTTP 請求取得 HTML
    ↓
  解析 HTML，找出所有電影卡片
    ↓
  對每個電影卡片：
    - 提取名稱
    - 提取圖片 URL
    - 提取評分
    - 提取類型
    ↓
  將此頁電影加入 all_movies
    ↓
  延遲 1 秒
  ↓
迴圈結束
  ↓
將 all_movies 匯出為 CSV
  ↓
結束
```

---

## 錯誤處理機制

程式具備完善的錯誤處理機制：

1. **網路錯誤**：
   - 連線逾時（10 秒）
   - HTTP 錯誤（404、500 等）
   - 其他網路異常

2. **解析錯誤**：
   - 找不到特定元素時回傳空字串
   - 印出警告訊息但不中斷程式

3. **資料驗證**：
   - 檢查是否至少有電影名稱
   - 匯出前檢查是否有資料

4. **檔案寫入錯誤**：
   - 捕捉 CSV 寫入異常
   - 顯示清楚的錯誤訊息

---

## 爬蟲的禮貌與倫理

本程式遵循爬蟲最佳實踐：

1. **加入 User-Agent**：識別為瀏覽器，避免被視為惡意程式
2. **設定請求延遲**：每頁之間間隔 1 秒，不造成伺服器負擔
3. **設定逾時限制**：避免長時間佔用連線
4. **尊重 robots.txt**：（建議使用前檢查網站的爬蟲政策）
5. **僅抓取必要資料**：不進行無意義的大量請求

---

## 常見問題 FAQ

### Q1: 為什麼有些電影沒有評分或類型？
A: 這是正常現象，程式會將缺失的欄位留空，不會影響其他資料的收集。

### Q2: 可以修改爬取頁數嗎？
A: 可以。修改 `main()` 函式中的 `total_pages = 10` 為你想要的數字。

### Q3: CSV 檔案在 Excel 中亂碼怎麼辦？
A: 程式已使用 `utf-8-sig` 編碼，應該能正常顯示。如果還有問題，可以用 Excel 的「資料 > 從文字」功能，選擇 UTF-8 編碼匯入。

### Q4: 如何加快爬取速度？
A: 可以減少 `time.sleep(1)` 的延遲時間，但不建議完全移除，以免對伺服器造成負擔或被封鎖。

### Q5: 程式執行時出現連線錯誤？
A: 請檢查：
- 網路連線是否正常
- 目標網站是否可以訪問
- 防火牆是否阻擋 Python 的網路連線

---

## 技術總結

### 使用的技術與套件

1. **requests**：處理 HTTP 請求
2. **BeautifulSoup4**：解析 HTML
3. **lxml**：高效能的 XML/HTML 解析器
4. **csv**：處理 CSV 檔案
5. **CSS 選擇器**：精確定位 HTML 元素

### 程式設計特色

- ✅ 模組化設計：每個函式職責單一，易於維護
- ✅ 完整的錯誤處理：不會因單一錯誤而崩潰
- ✅ 清楚的進度顯示：使用者可以即時了解執行狀態
- ✅ UTF-8 支援：完美處理中文內容
- ✅ 遵循爬蟲禮儀：不對目標網站造成負擔

---

## 授權與免責聲明

本專案僅供學習與研究使用。使用者應遵守目標網站的使用條款和 robots.txt 規範，不得將爬取的資料用於商業用途或違反相關法律法規。

---

## 聯絡資訊

如有任何問題或建議，歡迎提出 Issue 或 Pull Request。

**專案開發日期**: 2025-12-10
