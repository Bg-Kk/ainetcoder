#!/usr/bin/env python3
"""
网页截图工具 - Web Screenshot Tool
支持全页截图、元素截图、批量截图等功能
依赖: pip install selenium pillow requests playwright
"""

import os
import time
import argparse
from datetime import datetime
from pathlib import Path


# ============================================================
# 方案一：使用 Playwright（推荐，功能最强大）
# ============================================================

def screenshot_with_playwright(url: str, output_path: str = None, 
                                full_page: bool = True,
                                wait_seconds: int = 2,
                                width: int = 1920,
                                height: int = 1080) -> str:
    """
    使用 Playwright 截图（推荐方案）
    安装: pip install playwright && playwright install chromium
    
    Args:
        url: 目标网页 URL
        output_path: 截图保存路径（默认自动生成）
        full_page: 是否截取完整页面
        wait_seconds: 等待页面加载的秒数
        width: 浏览器宽度
        height: 浏览器高度
    
    Returns:
        截图文件路径
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("请先安装 Playwright: pip install playwright && playwright install chromium")
        return None

    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        domain = url.replace("https://", "").replace("http://", "").split("/")[0]
        output_path = f"screenshots/{domain}_{timestamp}.png"

    # 确保输出目录存在
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": width, "height": height},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()
        
        print(f"[*] 正在访问: {url}")
        page.goto(url, wait_until="networkidle", timeout=30000)
        
        # 等待页面稳定
        time.sleep(wait_seconds)
        
        # 截图
        page.screenshot(path=output_path, full_page=full_page)
        browser.close()

    print(f"[+] 截图已保存: {output_path}")
    return output_path


def batch_screenshot_playwright(urls: list, output_dir: str = "screenshots") -> list:
    """
    批量截图（Playwright 版本）
    
    Args:
        urls: URL 列表
        output_dir: 输出目录
    
    Returns:
        成功截图的文件路径列表
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("请先安装 Playwright: pip install playwright && playwright install chromium")
        return []

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080}
        )
        
        for i, url in enumerate(urls, 1):
            try:
                print(f"[{i}/{len(urls)}] 截图: {url}")
                page = context.new_page()
                page.goto(url, wait_until="networkidle", timeout=30000)
                time.sleep(1)
                
                # 生成文件名
                domain = url.replace("https://", "").replace("http://", "").split("/")[0]
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{output_dir}/{domain}_{timestamp}_{i}.png"
                
                page.screenshot(path=filename, full_page=True)
                page.close()
                results.append(filename)
                print(f"    [+] 保存至: {filename}")
                
            except Exception as e:
                print(f"    [-] 失败: {e}")
        
        browser.close()

    print(f"\n[*] 完成！成功截图 {len(results)}/{len(urls)} 个")
    return results


# ============================================================
# 方案二：使用 Selenium（兼容性最好）
# ============================================================

def screenshot_with_selenium(url: str, output_path: str = None,
                              full_page: bool = True,
                              wait_seconds: int = 2) -> str:
    """
    使用 Selenium 截图
    安装: pip install selenium webdriver-manager
    
    Args:
        url: 目标网页 URL
        output_path: 截图保存路径
        full_page: 是否截取完整页面（需要 PIL）
        wait_seconds: 等待页面加载的秒数
    
    Returns:
        截图文件路径
    """
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager
    except ImportError:
        print("请先安装依赖: pip install selenium webdriver-manager")
        return None

    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        domain = url.replace("https://", "").replace("http://", "").split("/")[0]
        output_path = f"screenshots/{domain}_{timestamp}.png"

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Chrome 选项配置
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    try:
        print(f"[*] 正在访问: {url}")
        driver.get(url)
        time.sleep(wait_seconds)

        if full_page:
            # 全页截图（通过调整窗口高度实现）
            total_height = driver.execute_script("return document.body.scrollHeight")
            driver.set_window_size(1920, total_height)
            time.sleep(0.5)

        driver.save_screenshot(output_path)
        print(f"[+] 截图已保存: {output_path}")

    finally:
        driver.quit()

    return output_path


# ============================================================
# 方案三：使用 requests + 截图 API（无需浏览器）
# ============================================================

def screenshot_with_api(url: str, output_path: str = None, api_key: str = None) -> str:
    """
    使用在线截图 API（适合服务器环境，无需安装浏览器）
    支持的免费 API：
    - screenshotone.com
    - urlbox.io
    - htmlcsstoimage.com
    
    Args:
        url: 目标网页 URL
        output_path: 截图保存路径
        api_key: API 密钥
    
    Returns:
        截图文件路径
    """
    import requests

    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        domain = url.replace("https://", "").replace("http://", "").split("/")[0]
        output_path = f"screenshots/{domain}_{timestamp}.png"

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # 示例：使用 screenshotone.com API
    # 免费计划：100次/月
    if not api_key:
        api_key = os.environ.get("SCREENSHOT_API_KEY", "demo")

    api_url = "https://api.screenshotone.com/take"
    params = {
        "access_key": api_key,
        "url": url,
        "full_page": "true",
        "format": "png",
        "viewport_width": "1920",
        "viewport_height": "1080",
    }

    print(f"[*] 请求截图 API: {url}")
    response = requests.get(api_url, params=params, timeout=30)

    if response.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(response.content)
        print(f"[+] 截图已保存: {output_path}")
        return output_path
    else:
        print(f"[-] API 请求失败: {response.status_code} - {response.text}")
        return None


# ============================================================
# 命令行接口
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="网页截图工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 单个截图（Playwright）
  python screenshot.py -u https://example.com

  # 全页截图，指定输出路径
  python screenshot.py -u https://example.com -o output.png --full-page

  # 批量截图（从文件读取URL列表）
  python screenshot.py --file urls.txt --output-dir screenshots/

  # 使用 Selenium
  python screenshot.py -u https://example.com --engine selenium

  # 使用 API
  python screenshot.py -u https://example.com --engine api --api-key YOUR_KEY
        """
    )
    
    parser.add_argument("-u", "--url", help="目标 URL")
    parser.add_argument("-o", "--output", help="输出文件路径", default=None)
    parser.add_argument("--output-dir", help="批量截图输出目录", default="screenshots")
    parser.add_argument("--file", help="包含 URL 列表的文件（每行一个 URL）")
    parser.add_argument("--full-page", action="store_true", default=True, help="截取完整页面")
    parser.add_argument("--wait", type=int, default=2, help="等待页面加载秒数")
    parser.add_argument("--width", type=int, default=1920, help="浏览器宽度")
    parser.add_argument("--height", type=int, default=1080, help="浏览器高度")
    parser.add_argument(
        "--engine",
        choices=["playwright", "selenium", "api"],
        default="playwright",
        help="截图引擎（默认: playwright）"
    )
    parser.add_argument("--api-key", help="截图 API 密钥")

    args = parser.parse_args()

    # 批量截图模式
    if args.file:
        with open(args.file, "r") as f:
            urls = [line.strip() for line in f if line.strip()]
        
        print(f"[*] 读取到 {len(urls)} 个 URL")
        
        if args.engine == "playwright":
            batch_screenshot_playwright(urls, args.output_dir)
        else:
            for url in urls:
                if args.engine == "selenium":
                    screenshot_with_selenium(url, wait_seconds=args.wait)
                elif args.engine == "api":
                    screenshot_with_api(url, api_key=args.api_key)
        return

    # 单个截图模式
    if not args.url:
        parser.print_help()
        return

    if args.engine == "playwright":
        screenshot_with_playwright(
            args.url, args.output,
            full_page=args.full_page,
            wait_seconds=args.wait,
            width=args.width,
            height=args.height
        )
    elif args.engine == "selenium":
        screenshot_with_selenium(
            args.url, args.output,
            full_page=args.full_page,
            wait_seconds=args.wait
        )
    elif args.engine == "api":
        screenshot_with_api(args.url, args.output, api_key=args.api_key)


if __name__ == "__main__":
    main()
