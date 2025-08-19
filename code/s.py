import requests
from bs4 import BeautifulSoup
import time
import random
import json
import os
from fake_useragent import UserAgent
from urllib.parse import quote
import hashlib

# 配置文件
CONFIG = {
    'username': '15568713710',
    'password': 'cg43291872',  # 替换为实际密码
    'max_retries': 3,  # 失败重试次数
    'delay_range': (1.5, 4.0),  # 请求延迟范围
    'proxy_enabled': False,  # 是否启用代理
    'save_to_json': True,  # 是否保存为JSON文件
    'pages_to_scrape': 5,  # 要爬取的页数
    'user_agent_rotation': True  # 是否轮换User-Agent
}

# 代理池（需要替换为实际可用的代理）
PROXY_POOL = [
    "http://123.45.67.89:8080",
    "http://111.222.333.444:8888",
    "http://55.66.77.88:3128",
]

# 创建会话保持登录状态
session = requests.Session()

def get_random_headers():
    """生成随机请求头"""
    ua = UserAgent()
    headers = {
        'User-Agent': ua.random if CONFIG['user_agent_rotation'] else 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'https://sh.lianjia.com/',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-User': '?1',
        'Cache-Control': 'max-age=0'
    }
    return headers

def get_random_proxy():
    """从代理池中随机选择一个代理"""
    if CONFIG['proxy_enabled'] and PROXY_POOL:
        return random.choice(PROXY_POOL)
    return None

def calculate_signature(params):
    """计算请求签名（模拟链家行为）"""
    timestamp = str(int(time.time() * 1000))
    signature = hashlib.md5(f"{params}{timestamp}".encode('utf-8')).hexdigest()
    return signature, timestamp

def login_lianjia():
    """登录链家账号"""
    login_url = 'https://passport.lianjia.com/cas/login?service=https://sh.lianjia.com/'
    
    # 获取登录页面提取所需参数
    response = session.get(
        login_url, 
        headers=get_random_headers(),
        verify=False
    )
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 提取登录所需参数
    execution = soup.select_one('input[name="execution"]')['value']
    lt = soup.select_one('input[name="lt"]')['value']
    _eventId = soup.select_one('input[name="_eventId"]')['value'] if soup.select_one('input[name="_eventId"]') else 'submit'
    
    # 计算签名和时间戳
    signature, timestamp = calculate_signature(f"{CONFIG['username']}{CONFIG['password']}")
    
    # 构造登录请求
    login_data = {
        'username': CONFIG['username'],
        'password': CONFIG['password'],
        'execution': execution,
        '_eventId': _eventId,
        'lt': lt,
        'verifyCode': '',
        'redirect': '',
        'signature': signature,
        'timestamp': timestamp
    }
    
    # 提交登录请求
    login_response = session.post(
        'https://passport.lianjia.com/cas/login',
        data=login_data,
        headers=get_random_headers(),
        proxies={'http': get_random_proxy()} if get_random_proxy() else None,
        allow_redirects=True
    )
    
    # 验证登录是否成功
    if 'ershoufang' in login_response.url:
        print("登录成功！")
        return True
    else:
        print("登录失败！可能原因：")
        print("1. 账号密码错误")
        print("2. 需要验证码（链家有时会要求验证码登录）")
        print("3. IP被封禁")
        return False

def scrape_page(page_num, retry_count=0):
    """爬取指定页码的二手房数据"""
    url = f'https://sh.lianjia.com/ershoufang/pg{page_num}/'
    
    # 添加随机参数避免缓存
    random_param = f"?rand={random.randint(1000, 9999)}"
    url += random_param
    
    try:
        response = session.get(
            url,
            headers=get_random_headers(),
            proxies={'http': get_random_proxy()} if get_random_proxy() else None,
            timeout=10
        )
        response.encoding = 'utf-8'
        
        # 检查是否被反爬
        if "访问验证" in response.text or "antispider" in response.text:
            print(f"页面 {page_num} 触发反爬机制")
            
            # 尝试解决反爬：等待一段时间后重试
            if retry_count < CONFIG['max_retries']:
                wait_time = random.uniform(5, 15)
                print(f"等待 {wait_time:.1f} 秒后重试 (尝试 {retry_count+1}/{CONFIG['max_retries']})")
                time.sleep(wait_time)
                return scrape_page(page_num, retry_count + 1)
            else:
                print(f"页面 {page_num} 重试次数已达上限，跳过")
                return []
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 解析房源列表
        houses = []
        items = soup.select('.sellListContent li.LOGCLICKDATA')
        
        if not items:
            print(f"页面 {page_num} 未找到房源数据，可能页面结构已变化")
            return []
        
        for item in items:
            try:
                title_elem = item.select_one('.title a')
                title = title_elem.text.strip() if title_elem else "无标题"
                
                price_elem = item.select_one('.totalPrice')
                price = price_elem.text.strip() if price_elem else "价格未知"
                
                unit_price_elem = item.select_one('.unitPriceValue')
                unit_price = unit_price_elem.text.strip() if unit_price_elem else "单价未知"
                
                house_info_elem = item.select_one('.houseInfo')
                house_info = house_info_elem.text.strip() if house_info_elem else "信息未知"
                
                # 提取更多信息
                position_info = item.select_one('.positionInfo')
                position = position_info.text.strip() if position_info else "位置信息未知"
                
                follow_info = item.select_one('.followInfo')
                follow = follow_info.text.strip() if follow_info else "关注信息未知"
                
                tag_elem = item.select_one('.tag span')
                tag = tag_elem.text.strip() if tag_elem else "标签未知"
                
                houses.append({
                    'title': title,
                    'price': price,
                    'unit_price': unit_price,
                    'house_info': house_info,
                    'position': position,
                    'follow_info': follow,
                    'tag': tag
                })
            except Exception as e:
                print(f"解析房源时出错: {str(e)}")
                continue
        
        print(f"第 {page_num} 页爬取完成，获取 {len(houses)} 条数据")
        return houses
    except requests.exceptions.RequestException as e:
        print(f"请求页面 {page_num} 时出错: {str(e)}")
        if retry_count < CONFIG['max_retries']:
            print(f"等待后重试 (尝试 {retry_count+1}/{CONFIG['max_retries']})")
            time.sleep(random.uniform(3, 8))
            return scrape_page(page_num, retry_count + 1)
        else:
            print(f"页面 {page_num} 重试次数已达上限，跳过")
            return []
    except Exception as e:
        print(f"爬取页面 {page_num} 时出错: {str(e)}")
        return []

def save_to_json(data, filename):
    """保存数据到JSON文件"""
    os.makedirs('data', exist_ok=True)
    filepath = os.path.join('data', filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"数据已保存到 {filepath}")

def display_statistics(houses):
    """显示数据统计信息"""
    if not houses:
        print("未获取到任何数据")
        return
    
    print("\n数据统计:")
    print(f"总房源数量: {len(houses)}")
    
    # 价格分布统计
    price_ranges = {
        '100万以下': 0,
        '100-200万': 0,
        '200-300万': 0,
        '300-500万': 0,
        '500万以上': 0
    }
    
    for house in houses:
        price_str = house['price'].replace('万', '').replace(',', '')
        try:
            price = float(price_str)
            if price < 100:
                price_ranges['100万以下'] += 1
            elif price < 200:
                price_ranges['100-200万'] += 1
            elif price < 300:
                price_ranges['200-300万'] += 1
            elif price < 500:
                price_ranges['300-500万'] += 1
            else:
                price_ranges['500万以上'] += 1
        except:
            pass
    
    print("\n价格分布:")
    for range_name, count in price_ranges.items():
        print(f"{range_name}: {count} 套房源 ({count/len(houses)*100:.1f}%)")
    
    # 区域分布统计
    region_counts = {}
    for house in houses:
        # 从位置信息中提取区域（如"普陀-长风" -> "普陀"）
        region = house['position'].split('-')[0] if '-' in house['position'] else house['position']
        region_counts[region] = region_counts.get(region, 0) + 1
    
    print("\n区域分布 (前5):")
    sorted_regions = sorted(region_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    for region, count in sorted_regions:
        print(f"{region}: {count} 套房源 ({count/len(houses)*100:.1f}%)")
    
    # 显示前3条数据
    print("\n示例数据 (前3条):")
    for i, house in enumerate(houses[:3], 1):
        print(f"{i}. {house['title']}")
        print(f"   价格: {house['price']}, 单价: {house['unit_price']}")
        print(f"   信息: {house['house_info']}")
        print(f"   位置: {house['position']}\n")

def main():
    """主函数"""
    print("=" * 50)
    print(f"链家网(上海)二手房数据爬虫 - 账号: {CONFIG['username']}")
    print("=" * 50)
    
    # 执行登录
    if not login_lianjia():
        print("登录失败，程序终止")
        return
    
    # 爬取数据
    all_houses = []
    for page in range(1, CONFIG['pages_to_scrape'] + 1):
        houses = scrape_page(page)
        all_houses.extend(houses)
        
        # 随机延迟防止被封
        delay = random.uniform(*CONFIG['delay_range'])
        print(f"等待 {delay:.1f} 秒后继续...")
        time.sleep(delay)
    
    # 显示统计信息
    display_statistics(all_houses)
    
    # 保存数据
    if CONFIG['save_to_json'] and all_houses:
        filename = f"lianjia_sh_ershoufang_{time.strftime('%Y%m%d_%H%M%S')}.json"
        save_to_json(all_houses, filename)

if __name__ == "__main__":
    main()