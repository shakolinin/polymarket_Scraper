"""
Polymarket Positions Scraper
Streamlit web application for scraping betting positions from Polymarket profile
"""
import streamlit as st
import pandas as pd
from playwright.sync_api import sync_playwright
import io
from typing import List, Dict, Optional
import time
import os
import tarfile
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Polymarket Positions Scraper",
    page_icon="📊",
    layout="wide"
)


def display_filtered_data(df: pd.DataFrame):
    """
    Отображает данные с возможностью поиска и фильтрации (как в Excel).
    
    Args:
        df: DataFrame с данными позиций
    """
    st.subheader("📋 Scraped Positions")
    
    # Инициализируем ключи для фильтров в session_state
    if 'search_query' not in st.session_state:
        st.session_state['search_query'] = ""
    
    # Быстрый поиск
    search_query = st.text_input(
        "🔍 Быстрый поиск",
        value=st.session_state.get('search_query', ''),
        placeholder="Введите текст для поиска по всем колонкам...",
        help="Поиск выполняется по всем колонкам одновременно",
        key='search_input'
    )
    
    # Сохраняем поисковый запрос
    st.session_state['search_query'] = search_query
    
    # Применяем поиск
    if search_query:
        # Создаем маску для поиска по всем колонкам
        mask = pd.Series([False] * len(df))
        for col in df.columns:
            mask |= df[col].astype(str).str.contains(search_query, case=False, na=False)
        df_filtered = df[mask].copy()
    else:
        df_filtered = df.copy()
    
    # Фильтры для каждой колонки
    st.subheader("🔽 Фильтры")
    
    # Функция для определения, является ли колонка числовой
    def is_numeric_column(series):
        """Проверяет, можно ли преобразовать значения колонки в числа"""
        if series.empty:
            return False
        # Пробуем преобразовать несколько значений
        sample = series.dropna().head(10)
        if len(sample) == 0:
            return False
        
        numeric_count = 0
        for val in sample:
            try:
                # Убираем пробелы, запятые и другие разделители
                val_str = str(val).replace(' ', '').replace(',', '').strip()
                if val_str:
                    float(val_str)
                    numeric_count += 1
            except:
                pass
        
        # Если хотя бы 70% значений можно преобразовать в числа, считаем колонку числовой
        return numeric_count >= len(sample) * 0.7
    
    # Функция для преобразования значения в число
    def to_numeric(value):
        """Преобразует значение в число, убирая пробелы и запятые"""
        try:
            if pd.isna(value):
                return None
            val_str = str(value).replace(' ', '').replace(',', '').strip()
            if val_str:
                return float(val_str)
        except:
            pass
        return None
    
    # Создаем колонки для фильтров (максимум 3 колонки в ряд)
    num_cols = len(df.columns)
    filter_cols = st.columns(min(num_cols, 3))
    
    filters = {}
    range_filters = {}  # Для диапазонов "от-до"
    
    for idx, col in enumerate(df.columns):
        with filter_cols[idx % 3]:
            # Проверяем, является ли колонка числовой
            is_numeric = is_numeric_column(df[col])
            
            if is_numeric:
                # Для числовых колонок - фильтр по диапазону
                st.markdown(f"**{col}** (диапазон)")
                
                # Получаем min и max значения
                numeric_values = []
                for val in df[col].dropna():
                    num_val = to_numeric(val)
                    if num_val is not None:
                        numeric_values.append(num_val)
                
                if numeric_values:
                    min_val = min(numeric_values)
                    max_val = max(numeric_values)
                    
                    # Инициализируем значения диапазона в session_state
                    range_from_key = f'range_from_{col}'
                    range_to_key = f'range_to_{col}'
                    
                    if range_from_key not in st.session_state:
                        st.session_state[range_from_key] = min_val
                    if range_to_key not in st.session_state:
                        st.session_state[range_to_key] = max_val
                    
                    # Два поля ввода для диапазона
                    col_from, col_to = st.columns(2)
                    with col_from:
                        range_from = st.number_input(
                            "От",
                            min_value=float(min_val),
                            max_value=float(max_val),
                            value=float(st.session_state[range_from_key]),
                            step=0.01 if min_val < 1 else 1.0,
                            key=f'range_from_input_{col}',
                            help=f"Минимальное значение: {min_val:.2f}"
                        )
                        st.session_state[range_from_key] = range_from
                    
                    with col_to:
                        range_to = st.number_input(
                            "До",
                            min_value=float(min_val),
                            max_value=float(max_val),
                            value=float(st.session_state[range_to_key]),
                            step=0.01 if min_val < 1 else 1.0,
                            key=f'range_to_input_{col}',
                            help=f"Максимальное значение: {max_val:.2f}"
                        )
                        st.session_state[range_to_key] = range_to
                    
                    range_filters[col] = (range_from, range_to)
            else:
                # Для текстовых колонок - мультиселект
                unique_values = df[col].dropna().unique().tolist()
                unique_values = [str(v) for v in unique_values if str(v).strip()]
                unique_values.sort()
                
                if len(unique_values) > 0:
                    # Инициализируем фильтр в session_state
                    filter_key = f'filter_{col}'
                    if filter_key not in st.session_state:
                        st.session_state[filter_key] = unique_values
                    
                    selected = st.multiselect(
                        f"**{col}**",
                        options=unique_values,
                        default=st.session_state[filter_key],
                        help=f"Выберите значения для фильтрации по колонке '{col}'",
                        key=f'filter_select_{col}'
                    )
                    st.session_state[filter_key] = selected
                    filters[col] = selected
    
    # Применяем текстовые фильтры
    for col, selected_values in filters.items():
        if selected_values:  # Если выбраны значения
            mask = df_filtered[col].astype(str).isin(selected_values)
            df_filtered = df_filtered[mask].copy()
    
    # Применяем фильтры по диапазону для числовых колонок
    for col, (range_from, range_to) in range_filters.items():
        # Преобразуем колонку в числовые значения
        numeric_series = df_filtered[col].apply(to_numeric)
        # Создаем маску: значение должно быть в диапазоне и не быть None
        mask = (numeric_series >= range_from) & (numeric_series <= range_to) & (numeric_series.notna())
        df_filtered = df_filtered[mask].copy()
    
    # Показываем статистику
    st.info(f"📊 Показано {len(df_filtered)} из {len(df)} записей")
    
    # Кнопки закачки над таблицей
    download_col1, download_col2 = st.columns(2)
    
    # Генерация Excel файла из отфильтрованных данных
    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
        df_filtered.to_excel(writer, sheet_name='Positions', index=False)
    excel_buffer.seek(0)
    
    # Генерация Excel файла со всеми данными
    excel_buffer_all = io.BytesIO()
    with pd.ExcelWriter(excel_buffer_all, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Positions', index=False)
    excel_buffer_all.seek(0)
    
    with download_col1:
        st.download_button(
            label="📥 Download Excel (Filtered)",
            data=excel_buffer,
            file_name="polymarket_positions_filtered.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            help="Скачать отфильтрованные данные в Excel",
            use_container_width=True
        )
    
    with download_col2:
        st.download_button(
            label="📥 Download Excel (All Data)",
            data=excel_buffer_all,
            file_name="polymarket_positions_all.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            help="Скачать все данные без фильтров",
            use_container_width=True
        )
    
    # Отображаем отфильтрованные данные
    st.dataframe(df_filtered, use_container_width=True, height=400)
    
    # Кнопка сброса фильтров
    if st.button("🔄 Сбросить все фильтры", use_container_width=True):
        # Сбрасываем все фильтры
        st.session_state['search_query'] = ""
        for col in df.columns:
            # Сбрасываем текстовые фильтры
            filter_key = f'filter_{col}'
            unique_values = df[col].dropna().unique().tolist()
            unique_values = [str(v) for v in unique_values if str(v).strip()]
            unique_values.sort()
            st.session_state[filter_key] = unique_values
            
            # Сбрасываем диапазоны для числовых колонок
            if is_numeric_column(df[col]):
                numeric_values = []
                for val in df[col].dropna():
                    num_val = to_numeric(val)
                    if num_val is not None:
                        numeric_values.append(num_val)
                if numeric_values:
                    st.session_state[f'range_from_{col}'] = min(numeric_values)
                    st.session_state[f'range_to_{col}'] = max(numeric_values)
        st.rerun()


def create_backup() -> Optional[bytes]:
    """
    Создаёт бэкап проекта и возвращает его как bytes.
    
    Returns:
        Bytes содержимого tar.gz архива или None в случае ошибки
    """
    try:
        project_dir = Path(__file__).parent
        backup_dir = project_dir / "backups"
        backup_dir.mkdir(exist_ok=True)
        
        # Создаём временный файл в памяти
        backup_buffer = io.BytesIO()
        
        with tarfile.open(fileobj=backup_buffer, mode='w:gz') as tar:
            # Добавляем основные файлы
            files_to_backup = [
                'app.py',
                'requirements.txt',
                '*.sh',
                '*.md',
                '.streamlit',
            ]
            
            # Добавляем app.py
            if (project_dir / 'app.py').exists():
                tar.add(project_dir / 'app.py', arcname='app.py')
            
            # Добавляем requirements.txt
            if (project_dir / 'requirements.txt').exists():
                tar.add(project_dir / 'requirements.txt', arcname='requirements.txt')
            
            # Добавляем все .sh файлы
            for sh_file in project_dir.glob('*.sh'):
                tar.add(sh_file, arcname=sh_file.name)
            
            # Добавляем все .md файлы
            for md_file in project_dir.glob('*.md'):
                tar.add(md_file, arcname=md_file.name)
            
            # Добавляем .streamlit конфигурацию
            streamlit_dir = project_dir / '.streamlit'
            if streamlit_dir.exists():
                tar.add(streamlit_dir, arcname='.streamlit')
        
        backup_buffer.seek(0)
        return backup_buffer.getvalue()
    
    except Exception as e:
        st.error(f"Ошибка при создании бэкапа: {str(e)}")
        return None


def get_backup_list() -> List[str]:
    """
    Возвращает список доступных бэкапов.
    
    Returns:
        Список путей к файлам бэкапов
    """
    try:
        project_dir = Path(__file__).parent
        backup_dir = project_dir / "backups"
        if not backup_dir.exists():
            return []
        
        backups = sorted(
            [str(f) for f in backup_dir.glob('backup_*.tar.gz')],
            reverse=True
        )
        return backups
    except:
        return []


def extract_trader_name(url: str) -> str:
    """
    Извлекает имя трейдера из URL профиля Polymarket.
    
    Args:
        url: URL профиля Polymarket (например, https://polymarket.com/@FirstOrder?tab=positions)
        
    Returns:
        Имя трейдера (например, FirstOrder) или пустая строка
    """
    import re
    # Ищем паттерн @username в URL
    match = re.search(r'@([^/?]+)', url)
    if match:
        return match.group(1)
    return ""


def scrape_polymarket_positions(url: str, trader_name: str = "") -> List[Dict]:
    """
    Scrapes betting positions from a Polymarket profile page.
    
    Args:
        url: URL of the Polymarket profile with positions tab
        trader_name: Name of the trader (will be added to each position)
        
    Returns:
        List of dictionaries containing position data with trader field
    """
    positions = []
    
    # Если имя трейдера не передано, извлекаем из URL
    if not trader_name:
        trader_name = extract_trader_name(url)
    
    with sync_playwright() as p:
        try:
            # Launch browser
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            page = context.new_page()
            
            # Navigate to the page with longer timeout and different wait strategy
            try:
                page.goto(url, wait_until='domcontentloaded', timeout=120000)
            except Exception as nav_error:
                # Try with networkidle if domcontentloaded fails
                try:
                    page.goto(url, wait_until='networkidle', timeout=120000)
                except:
                    # Last resort - just load the page
                    page.goto(url, timeout=120000)
                    time.sleep(5)  # Wait for content to load
            
            # Wait for page to fully load
            time.sleep(5)
            
            # Wait for the positions table to load
            # Try multiple selectors as Polymarket may use different structures
            table_selectors = [
                'table',
                '[data-testid*="position"]',
                '.positions-table',
                'tbody tr',
                '[class*="position"]',
                '[class*="Position"]',
                'a[href*="/event/"]'  # At least market links
            ]
            
            table_loaded = False
            for selector in table_selectors:
                try:
                    page.wait_for_selector(selector, timeout=15000, state='visible')
                    table_loaded = True
                    break
                except:
                    continue
            
            if not table_loaded:
                # Wait more for dynamic React content
                st.warning("⏳ Waiting for content to load...")
                time.sleep(10)
            
            # Scroll to load all content (lazy loading)
            try:
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(3)
                page.evaluate("window.scrollTo(0, 0)")
                time.sleep(2)
                # Scroll again to trigger lazy loading
                page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                time.sleep(2)
            except:
                pass
            
            # Wait for React to render
            time.sleep(5)
            
            # Try to find table rows
            # Look for rows that contain position data
            row_selectors = [
                'tbody tr',
                'tr[class*="position"]',
                'tr[class*="Position"]',
                'table tr',
                '[data-testid*="row"]',
                'div[class*="position"]',
                'div[class*="Position"]'
            ]
            
            rows = None
            for selector in row_selectors:
                try:
                    all_rows = page.query_selector_all(selector)
                    if all_rows and len(all_rows) > 0:
                        # Filter out header rows - only keep rows with market links
                        rows = [r for r in all_rows if r.query_selector('a[href*="/event/"]')]
                        if rows and len(rows) > 0:
                            break
                except:
                    continue
            
            if not rows or len(rows) == 0:
                # Wait a bit more and try again
                st.info("⏳ Waiting for table to appear...")
                time.sleep(5)
                
                # Try again with different selectors
                for selector in row_selectors:
                    try:
                        all_rows = page.query_selector_all(selector)
                        if all_rows and len(all_rows) > 0:
                            rows = [r for r in all_rows if r.query_selector('a[href*="/event/"]')]
                            if rows and len(rows) > 0:
                                break
                    except:
                        continue
                
                # If still no rows, try alternative approach
                if not rows or len(rows) == 0:
                    market_links = page.query_selector_all('a[href*="/event/"]')
                    if market_links and len(market_links) > 0:
                        st.warning(f"⚠️ Found {len(market_links)} market links but couldn't find table structure. Trying alternative parsing...")
                        alt_positions = scrape_alternative_structure(page, trader_name)
                        if alt_positions:
                            return alt_positions
                        else:
                            st.error("❌ Could not extract position data from market links. The page structure may have changed.")
                            return []
                    else:
                        st.error("❌ No market links found. The page may not have loaded correctly or the URL is incorrect.")
                        st.info("💡 Make sure the URL includes '?tab=positions' and the profile has active positions.")
                        return []
            
            # Process each row
            for row in rows:
                try:
                    position_data = extract_position_from_row(row, page, trader_name)
                    if position_data and position_data.get('market'):
                        # Если название маркета не найдено, попробуем получить из страницы
                        if not position_data.get('market_name'):
                            position_data['market_name'] = get_market_name_from_page(position_data['market'], page)
                        positions.append(position_data)
                except Exception as e:
                    # Skip rows that fail to parse
                    continue
            
            browser.close()
            
        except Exception as e:
            raise Exception(f"Scraping error: {str(e)}")
    
    return positions


def get_market_name_from_page(market_url: str, page) -> str:
    """
    Получает название маркета из текущей страницы по его URL.
    
    Args:
        market_url: URL маркета
        page: Playwright page object
        
    Returns:
        Название маркета или пустая строка
    """
    try:
        # Извлекаем ID маркета из URL
        if '/event/' in market_url:
            market_id = market_url.split('/event/')[-1].split('/')[0]
            # Ищем ссылку с этим ID
            link = page.query_selector(f'a[href*="/event/{market_id}"]')
            if link:
                link_text = link.inner_text().strip()
                if link_text and len(link_text) > 0:
                    return link_text
        
        return ''
    except:
        return ''


def extract_position_from_row(row, page, trader_name: str = "") -> Optional[Dict]:
    """
    Extracts position data from a table row.
    
    Args:
        row: Playwright element handle for the row
        page: Playwright page object
        trader_name: Name of the trader
        
    Returns:
        Dictionary with position data or None
    """
    try:
        position = {
            'market': '',
            'market_name': '',  # Название маркета
            'dist': '',
            'avg ': '',  # Note: trailing space as requested
            'Current': '',
            'amount': '',  # Количество акций (shares)
            'trader': trader_name  # Имя трейдера
        }
        
        # Extract market URL from link
        try:
            market_link = row.query_selector('a[href*="/event/"]')
            if market_link:
                href = market_link.get_attribute('href')
                if href:
                    if href.startswith('http'):
                        position['market'] = href
                    else:
                        position['market'] = f"https://polymarket.com{href}"
                    
                    # Extract market name from link text
                    try:
                        link_text = market_link.inner_text().strip()
                        if link_text and len(link_text) > 0:
                            position['market_name'] = link_text
                    except:
                        pass
        except:
            pass
        
        # Extract all cells/text content
        cells = row.query_selector_all('td, th')
        cell_texts = []
        
        for cell in cells:
            try:
                text = cell.inner_text().strip() if cell else ''
                if text:
                    cell_texts.append(text)
            except:
                continue
        
        # If no cells found, try getting text from row directly
        if not cell_texts:
            try:
                row_text = row.inner_text().strip()
                if row_text:
                    cell_texts = [t.strip() for t in row_text.split('\n') if t.strip()]
            except:
                pass
        
        # Parse the data based on structure
        # Try to identify columns by content patterns
        
        # Find dist (outcome label) - usually "Yes", "No", or other labels
        for i, text in enumerate(cell_texts):
            text_lower = text.lower()
            # Skip if it's a URL or price
            if 'http' in text_lower or '$' in text or '%' in text or text.replace('.', '').replace(',', '').isdigit():
                continue
            # Check if it looks like an outcome label
            if len(text) < 50 and (text in ['Yes', 'No', 'Up', 'Down'] or 
                                   'trump' in text_lower or 'biden' in text_lower or
                                   any(word in text_lower for word in ['win', 'lose', 'over', 'under'])):
                position['dist'] = text
                break
        
        # Find avg (average price) - look for price patterns
        # Usually appears as "XX¢" or "XX.XX¢"
        import re
        for i, text in enumerate(cell_texts):
            # Look for price with ¢ symbol
            if '¢' in text:
                # Extract numeric value before ¢
                price_match = re.search(r'(\d+\.?\d*)\s*¢', text)
                if price_match:
                    position['avg '] = price_match.group(1)
                    break
                # Alternative: look for pattern like "at XX¢"
                avg_match = re.search(r'at\s+(\d+\.?\d*)\s*¢', text, re.I)
                if avg_match:
                    position['avg '] = avg_match.group(1)
                    break
        
        # Find Current price - usually 100¢ or similar
        for i, text in enumerate(cell_texts):
            if '100' in text and '¢' in text:
                position['Current'] = '100'
                break
            elif '¢' in text and position.get('avg ') not in text:
                # Another price that's not avg
                import re
                price_match = re.search(r'(\d+\.?\d*)\s*¢', text)
                if price_match:
                    position['Current'] = price_match.group(1)
                    break
        
        # Find amount - количество акций (например: "5 699,5 shares at 55¢")
        import re
        for i, text in enumerate(cell_texts):
            # Ищем паттерн "число shares at"
            amount_match = re.search(r'([\d,\s]+\.?\d*)\s+shares\s+at', text, re.I)
            if amount_match:
                position['amount'] = amount_match.group(1).strip()
                break
        
        # Alternative: if we have the row text, try to parse it
        if not position.get('amount'):
            try:
                row_text = row.inner_text()
                # Ищем паттерн "число shares at" в полном тексте строки
                amount_match = re.search(r'([\d,\s]+\.?\d*)\s+shares\s+at', row_text, re.I)
                if amount_match:
                    position['amount'] = amount_match.group(1).strip()
            except:
                pass
        
        # Only return if we have at least market URL
        if position['market']:
            return position
        
    except Exception as e:
        return None
    
    return None


def scrape_alternative_structure(page, trader_name: str = "") -> List[Dict]:
    """
    Alternative scraping method when table structure is not found.
    Tries to extract data from page content directly.
    
    Args:
        page: Playwright page object
        trader_name: Name of the trader
    """
    positions = []
    
    try:
        # Get all market links
        market_links = page.query_selector_all('a[href*="/event/"]')
        
        if not market_links or len(market_links) == 0:
            return []
        
        st.info(f"🔍 Found {len(market_links)} market links. Extracting data...")
        
        for link in market_links:
            try:
                href = link.get_attribute('href')
                if not href:
                    continue
                
                if not href.startswith('http'):
                    href = f"https://polymarket.com{href}"
                
                position = {
                    'market': href,
                    'market_name': '',
                    'dist': '',
                    'avg ': '',
                    'Current': '',
                    'amount': '',
                    'trader': trader_name
                }
                
                # Extract market name from link text
                try:
                    link_text = link.inner_text().strip()
                    if link_text:
                        position['market_name'] = link_text
                except:
                    pass
                
                # Try multiple strategies to find related data
                import re
                
                # Strategy 1: Find parent container
                try:
                    parent = link.evaluate_handle('el => el.closest("tr") || el.closest("div") || el.closest("li") || el.parentElement')
                    if parent:
                        parent_elem = parent.as_element() if hasattr(parent, 'as_element') else parent
                        if parent_elem:
                            parent_text = parent_elem.inner_text() if hasattr(parent_elem, 'inner_text') else ''
                            
                            # Extract dist from parent
                            dist_patterns = [
                                r'\b(Yes|No|Up|Down)\b',
                                r'\b(Trump|Biden)\b',
                                r'(Win|Lose|Over|Under)',
                            ]
                            for pattern in dist_patterns:
                                dist_match = re.search(pattern, parent_text, re.I)
                                if dist_match:
                                    position['dist'] = dist_match.group(1)
                                    break
                            
                            # Extract prices
                            prices = re.findall(r'(\d+\.?\d*)\s*¢', parent_text)
                            if prices:
                                if len(prices) >= 2:
                                    position['avg '] = prices[0]
                                    position['Current'] = prices[1]
                                elif len(prices) == 1:
                                    position['avg '] = prices[0]
                                    # Check if 100 is mentioned
                                    if '100' in parent_text:
                                        position['Current'] = '100'
                            
                            # Extract amount - количество акций
                            amount_match = re.search(r'([\d,\s]+\.?\d*)\s+shares\s+at', parent_text, re.I)
                            if amount_match:
                                position['amount'] = amount_match.group(1).strip()
                except:
                    pass
                
                # Strategy 2: Look for siblings using JavaScript
                try:
                    siblings_text = link.evaluate('''
                        el => {
                            const parent = el.parentElement;
                            if (!parent) return '';
                            return Array.from(parent.children)
                                .map(child => child.innerText || child.textContent || '')
                                .join(' ');
                        }
                    ''')
                    if siblings_text and not position.get('dist'):
                        dist_match = re.search(r'\b(Yes|No|Up|Down)\b', siblings_text, re.I)
                        if dist_match:
                            position['dist'] = dist_match.group(1)
                    
                    if siblings_text and not position.get('avg '):
                        prices = re.findall(r'(\d+\.?\d*)\s*¢', siblings_text)
                        if prices:
                            position['avg '] = prices[0]
                    
                    if siblings_text and not position.get('amount'):
                        amount_match = re.search(r'([\d,\s]+\.?\d*)\s+shares\s+at', siblings_text, re.I)
                        if amount_match:
                            position['amount'] = amount_match.group(1).strip()
                except:
                    pass
                
                # Strategy 3: Get text from the link itself and nearby elements
                try:
                    link_text = link.inner_text()
                    if link_text:
                        # Check if link text contains outcome
                        if any(word in link_text for word in ['Yes', 'No', 'Up', 'Down']):
                            for word in ['Yes', 'No', 'Up', 'Down']:
                                if word in link_text:
                                    position['dist'] = word
                                    break
                except:
                    pass
                
                # Strategy 4: Look for data attributes or specific classes
                try:
                    # Try to find outcome in data attributes
                    data_outcome = link.get_attribute('data-outcome') or link.get_attribute('data-label')
                    if data_outcome:
                        position['dist'] = data_outcome
                except:
                    pass
                
                # Если название маркета не найдено, попробуем получить из ссылки
                if not position.get('market_name'):
                    try:
                        link_text = link.inner_text().strip()
                        if link_text:
                            position['market_name'] = link_text
                    except:
                        pass
                
                # Only add if we have at least market URL
                if position['market']:
                    positions.append(position)
                    
            except Exception as e:
                continue
        
        # Strategy 5: Parse full page HTML for better context
        if positions:
            try:
                page_html = page.content()
                import re
                
                # For each position, find its context in HTML
                for pos in positions:
                    # Extract market ID from URL
                    market_id = pos['market'].split('/event/')[-1].split('?')[0] if '/event/' in pos['market'] else ''
                    
                    if market_id:
                        # Find HTML block containing this market
                        pattern = re.escape(market_id) + r'.{0,2000}'
                        match = re.search(pattern, page_html, re.I | re.DOTALL)
                        if match:
                            html_block = match.group(0)
                            
                            # Extract text from HTML block
                            text_block = re.sub(r'<[^>]+>', ' ', html_block)
                            text_block = ' '.join(text_block.split())
                            
                            # Extract missing data
                            if not pos.get('dist'):
                                dist_match = re.search(r'\b(Yes|No|Up|Down)\b', text_block, re.I)
                                if dist_match:
                                    pos['dist'] = dist_match.group(1)
                            
                            if not pos.get('avg '):
                                # Look for "at XX¢" pattern
                                avg_match = re.search(r'at\s+(\d+\.?\d*)\s*¢', text_block, re.I)
                                if avg_match:
                                    pos['avg '] = avg_match.group(1)
                                else:
                                    prices = re.findall(r'(\d+\.?\d*)\s*¢', text_block)
                                    if prices:
                                        pos['avg '] = prices[0]
                            
                            if not pos.get('Current'):
                                if '100' in text_block or '100¢' in text_block:
                                    pos['Current'] = '100'
                            
                            if not pos.get('amount'):
                                amount_match = re.search(r'([\d,\s]+\.?\d*)\s+shares\s+at', text_block, re.I)
                                if amount_match:
                                    pos['amount'] = amount_match.group(1).strip()
            except Exception as e:
                pass
        
        # Don't filter - return all positions with market URLs even if other fields are empty
        # User can see what was found and what wasn't
        positions = [p for p in positions if p.get('market')]
        
        if positions:
            # Count how many have complete data
            complete = sum(1 for p in positions if p.get('dist') or p.get('avg ') or p.get('amount'))
            st.info(f"📊 Found {len(positions)} positions. {complete} with complete data.")
            
            # Show sample of what was extracted for debugging
            if len(positions) > 0:
                sample = positions[0]
                with st.expander("🔍 Debug: Sample extracted data"):
                    st.json(sample)
        else:
            st.warning("⚠️ Found market links but couldn't extract any position data.")
    
    except Exception as e:
        st.error(f"Error in alternative parsing: {str(e)}")
        import traceback
        st.code(traceback.format_exc())
    
    return positions


# Title
st.title("📊 Polymarket Positions Scraper")

# Боковая панель для бэкапов
with st.sidebar:
    st.header("💾 Бэкап проекта")
    
    # Создать новый бэкап
    if st.button("📦 Создать новый бэкап", use_container_width=True):
        with st.spinner("Создание бэкапа..."):
            backup_data = create_backup()
            if backup_data:
                backup_filename = f"polymarket_scraper_backup_{time.strftime('%Y%m%d_%H%M%S')}.tar.gz"
                st.download_button(
                    label="⬇️ Скачать бэкап",
                    data=backup_data,
                    file_name=backup_filename,
                    mime="application/gzip",
                    use_container_width=True,
                    key='download_new_backup'
                )
                st.success("✅ Бэкап создан!")
            else:
                st.error("❌ Ошибка при создании бэкапа")
    
    st.divider()
    
    # Список существующих бэкапов
    st.subheader("📋 Доступные бэкапы")
    backup_list = get_backup_list()
    
    if backup_list:
        # Показываем последние 5 бэкапов
        for backup_path in backup_list[:5]:
            backup_file = Path(backup_path)
            backup_name = backup_file.name
            backup_time = time.ctime(backup_file.stat().st_mtime)
            backup_size = backup_file.stat().st_size / 1024  # KB
            
            with st.expander(f"📦 {backup_name} ({backup_size:.1f} KB)"):
                st.caption(f"Создан: {backup_time}")
                try:
                    with open(backup_path, 'rb') as f:
                        backup_data = f.read()
                    st.download_button(
                        label="⬇️ Скачать",
                        data=backup_data,
                        file_name=backup_name,
                        mime="application/gzip",
                        key=f'download_{backup_name}'
                    )
                except Exception as e:
                    st.error(f"Ошибка: {str(e)}")
        
        if len(backup_list) > 5:
            st.caption(f"И ещё {len(backup_list) - 5} бэкапов...")
    else:
        st.info("Бэкапы не найдены. Создайте новый бэкап.")
    
    st.divider()
    st.caption("💡 Бэкап включает все файлы проекта кроме venv и кэша")

# Default URL
default_url = "https://polymarket.com/@FirstOrder?tab=positions"

# Input field for multiple URLs
st.markdown("**Введите одну или несколько ссылок на профили Polymarket (по одной на строку):**")
urls_text = st.text_area(
    "Polymarket Profile URLs:",
    value=default_url,
    help="Введите URL профилей Polymarket, по одному на строку. Каждая ссылка будет обработана отдельно, и имя трейдера будет извлечено из URL.",
    height=150
)

# Автообновление
auto_refresh_col1, auto_refresh_col2, auto_refresh_col3 = st.columns([2, 2, 3])
with auto_refresh_col1:
    auto_refresh_enabled = st.checkbox(
        "🔄 Автообновление",
        value=st.session_state.get('auto_refresh_enabled', False),
        help="Включить автоматическое обновление данных"
    )
    st.session_state['auto_refresh_enabled'] = auto_refresh_enabled

with auto_refresh_col2:
    if auto_refresh_enabled:
        refresh_interval = st.number_input(
            "Интервал (минуты)",
            min_value=1,
            max_value=60,
            value=st.session_state.get('refresh_interval', 5),
            step=1,
            help="Интервал обновления в минутах"
        )
        st.session_state['refresh_interval'] = refresh_interval
    else:
        st.write("")  # Пустое место для выравнивания

with auto_refresh_col3:
    if auto_refresh_enabled:
        if 'last_refresh_time' in st.session_state:
            last_refresh = st.session_state['last_refresh_time']
            elapsed = time.time() - last_refresh
            next_refresh = (refresh_interval * 60) - elapsed
            if next_refresh > 0:
                minutes = int(next_refresh // 60)
                seconds = int(next_refresh % 60)
                st.info(f"⏱️ Следующее обновление через {minutes}:{seconds:02d}")
            else:
                st.info("🔄 Обновление...")

# Показываем сохранённые данные, если они есть
if 'df_original' in st.session_state and not st.session_state['df_original'].empty:
    st.info("💾 Используются ранее загруженные данные. Запустите новый скрапинг для обновления.")
    display_filtered_data(st.session_state['df_original'])

# Проверка автообновления
if auto_refresh_enabled and 'df_original' in st.session_state and not st.session_state['df_original'].empty:
    if 'last_refresh_time' not in st.session_state:
        st.session_state['last_refresh_time'] = time.time()
    
    elapsed = time.time() - st.session_state['last_refresh_time']
    refresh_seconds = refresh_interval * 60
    
    if elapsed >= refresh_seconds:
        # Время обновления - автоматически запускаем скрапинг
        if 'urls_for_refresh' in st.session_state and st.session_state['urls_for_refresh']:
            st.session_state['last_refresh_time'] = time.time()
            st.session_state['auto_refresh_trigger'] = True
            st.rerun()

# Автоматический запуск скрапинга при автообновлении
auto_refresh_triggered = st.session_state.get('auto_refresh_trigger', False)

# Если автообновление сработало, используем сохранённые URLs
if auto_refresh_triggered and 'urls_for_refresh' in st.session_state:
    urls_text = '\n'.join(st.session_state['urls_for_refresh'])
    st.info("🔄 Автоматическое обновление данных...")

# Scrape button или автоматический запуск
if st.button("🔍 Scrape Data", type="primary") or auto_refresh_triggered:
    if not urls_text or 'polymarket.com' not in urls_text:
        st.error("❌ Please enter at least one valid Polymarket URL")
    else:
        # Разбиваем на отдельные URL (по строкам)
        urls = [url.strip() for url in urls_text.split('\n') if url.strip() and 'polymarket.com' in url.strip()]
        
        if not urls:
            st.error("❌ No valid URLs found. Please enter URLs containing 'polymarket.com'")
        else:
            st.info(f"📋 Обработка {len(urls)} ссылок...")
            
            all_positions = []
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for idx, url in enumerate(urls):
                # Извлекаем имя трейдера из URL
                trader_name = extract_trader_name(url)
                if not trader_name:
                    trader_name = f"Trader_{idx+1}"
                
                status_text.text(f"🔄 Обработка {idx+1}/{len(urls)}: {trader_name}...")
                progress_bar.progress((idx + 1) / len(urls))
                
                try:
                    with st.spinner(f"Scraping {trader_name}..."):
                        # Scrape the data для текущего URL
                        positions_data = scrape_polymarket_positions(url, trader_name)
                        
                        if positions_data:
                            all_positions.extend(positions_data)
                            st.success(f"✅ {trader_name}: найдено {len(positions_data)} позиций")
                        else:
                            st.warning(f"⚠️ {trader_name}: позиции не найдены")
                            
                except Exception as e:
                    st.error(f"❌ Ошибка при обработке {trader_name}: {str(e)}")
                    continue
            
            progress_bar.empty()
            status_text.empty()
            
            if not all_positions:
                st.error("❌ No positions found in any of the URLs. Please check the URLs and ensure the profiles have positions.")
                st.info("💡 Tips:")
                st.info("• Make sure each URL includes '?tab=positions'")
                st.info("• The profiles must have active positions")
                st.info("• Try refreshing the page in a regular browser first")
            else:
                # Create DataFrame with proper column order (без колонки market)
                df = pd.DataFrame(all_positions)
                
                # Reorder columns: trader, market_name, dist, avg , Current, amount (без market)
                column_order = ['trader', 'market_name', 'dist', 'avg ', 'Current', 'amount']
                # Only include columns that exist in the dataframe
                available_columns = [col for col in column_order if col in df.columns]
                # Добавляем остальные колонки, если они есть
                other_columns = [col for col in df.columns if col not in available_columns]
                df = df[available_columns + other_columns]
                
                # Сохраняем данные в session_state для работы с фильтрами
                st.session_state['df_original'] = df.copy()
                st.session_state['df_filtered'] = df.copy()
                
                # Сохраняем URLs для автообновления
                st.session_state['urls_for_refresh'] = urls
                st.session_state['last_refresh_time'] = time.time()
                
                # Сбрасываем флаг автообновления, если он был установлен
                if 'auto_refresh_trigger' in st.session_state:
                    del st.session_state['auto_refresh_trigger']
                
                # Display success message
                traders_count = df['trader'].nunique() if 'trader' in df.columns else 0
                st.success(f"✅ Successfully scraped {len(df)} positions from {traders_count} trader(s)!")
                
                # Display the data with filters
                display_filtered_data(df)

