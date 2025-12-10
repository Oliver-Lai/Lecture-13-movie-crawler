# Design: Add Movie Scraper

## Architecture Overview
Single-file Python script that orchestrates web scraping, data extraction, and CSV export.

## Component Design

### 1. Web Scraper Module
**Responsibility**: Fetch HTML content from target URLs

**Key Functions**:
- `fetch_page(url)`: Retrieves HTML content with proper headers
- `get_page_url(page_num)`: Constructs URLs for pagination

**Technical Decisions**:
- Use `requests` library for HTTP requests
- Add User-Agent header to avoid blocking
- Include timeout handling (10 seconds)

### 2. Data Extractor Module
**Responsibility**: Parse HTML and extract movie data

**Key Functions**:
- `extract_movies(html)`: Parses HTML and returns list of movie dictionaries
- `extract_movie_info(element)`: Extracts individual movie fields

**Technical Decisions**:
- Use `BeautifulSoup` with `lxml` parser for efficient parsing
- Extract data based on observed HTML structure:
  - Movie name: From link text and title
  - Image URL: From `img` tag within movie card
  - Rating: From score display element
  - Genres: From category/genre text
- Return `None` or empty string for missing optional fields

### 3. CSV Export Module
**Responsibility**: Write extracted data to CSV file

**Key Functions**:
- `export_to_csv(movies, filename)`: Writes movie list to CSV

**Technical Decisions**:
- Use Python's built-in `csv` module
- Column order: Name, Image URL, Rating, Genres
- Use UTF-8 encoding for Chinese characters
- Handle None values by writing empty strings

## Data Flow
```
1. Main Loop (pages 1-10)
   ↓
2. Fetch Page HTML → requests
   ↓
3. Parse HTML → BeautifulSoup
   ↓
4. Extract Movie Data → Custom parser
   ↓
5. Accumulate in List
   ↓
6. Export to CSV → csv module
```

## Error Handling Strategy
- **Network Errors**: Catch `requests.exceptions` and log error, continue to next page
- **Parse Errors**: Log warning if movie element cannot be parsed, skip that movie
- **Missing Fields**: Use N/A or empty string for optional fields
- **File Write Errors**: Fail fast with clear error message

## Alternative Approaches Considered
1. **Selenium for dynamic content**: Not needed as website uses server-side rendering
2. **Scrapy framework**: Overkill for simple 10-page scraping task
3. **Async requests**: Not necessary for small scale (10 pages)

## Performance Considerations
- Sequential page requests (not parallel) to be respectful to server
- Add 1-second delay between page requests
- Expected total runtime: ~15-20 seconds for 10 pages

## Data Schema
CSV output format:
```csv
Movie Name,Image URL,Rating,Genres
霸王别姬 - Farewell My Concubine,https://...,9.5,剧情 爱情
这个杀手不太冷 - Léon,https://...,9.5,剧情 动作 犯罪
```

## Testing Strategy
- Manual testing with actual website
- Verify CSV output format
- Test with different page ranges
- Verify handling of movies with missing ratings/genres
