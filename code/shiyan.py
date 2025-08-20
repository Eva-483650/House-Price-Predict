import requests
import parsel
import time
import logging
import openpyxl
import os
import random
CONFIG = {
    'delay_range': (0.1, 0.5)  # 延迟范围，单位为秒
}

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
def extract_house_info(li):
    """从单个房源项中提取信息"""
    try:
        title = li.css('.title a::text').get()
        href = li.css('.title a::attr(href)').get()
        area_list = li.css('.flood a::text').getall()
        area = '_'.join(area_list)
        house_info = li.css('.houseInfo::text').get().split('|')
        unit_type = house_info[0] if len(house_info) >= 0 else '无户型'
        acreage = house_info[1] if len(house_info) >= 1 else '无面积'
        path = house_info[2] if len(house_info) >= 2 else '无朝向'
        furnish = house_info[3] if len(house_info) >= 3 else '无装修'
        floor = house_info[4] if len(house_info) >= 4 else '无楼层'
        time_1 = house_info[5] if len(house_info) >= 5 else '无建立时间'
        house_type = house_info[6] if len(house_info) >= 6 else '无房子类型'
        follow_info = li.css('.followInfo::text').get().split('/')
        follow_man = follow_info[0] if len(follow_info) >= 0 else '无关注人数'
        updated = follow_info[1] if len(follow_info) >= 1 else '无发布时间'
        tag_list = li.css('.tag span::text').getall()
        tag = '_'.join(tag_list) if tag_list else '无标签'
        total_price = (li.css('.totalPrice span::text').get() or '无总价') + '万'
        unit_price = (li.css('.unitPrice span::text').get() or '无单价').replace('单价', '')

        return {
            '标题': title,
            '地区': area,
            '户型': unit_type,
            '面积': acreage,
            '朝向': path,
            '装修': furnish,
            '楼层': floor,
            '建立时间': time_1,
            '房子类型': house_type,
            '标签': tag,
            '总价': total_price,
            '单价': unit_price,
            '关注人数': follow_man,
            '发布时间': updated,
            '详情页': href,
        }
    except Exception as e:
        logging.error(f"提取数据出错: {e}")
        return None
def scrape_page(page):
    """爬取单个页面的数据"""
    url = f'https://cd.lianjia.com/ershoufang/tianfuxinqunanqu/pg{page}/'
    headers = {
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36 Edg/127.0.0.0'
    }

    try:
        # 设置代理IP，格式如下
        proxies = {
            'http': 'http://d3176594012:123456@221.234.28.180:22481',
            'https': 'http://d3176594012:123456@221.234.28.180:22481'
        }
        response = requests.get(url=url, headers=headers, proxies=proxies)
        response.raise_for_status()
        selector = parsel.Selector(response.text)
        lis = selector.css('.sellListContent li')
        for li in lis:
            house_info = extract_house_info(li)
            if house_info:
                yield house_info
    except requests.RequestException as e:
        logging.error(f"请求失败: {e}")
def create_table_if_not_exists():
    """创建数据库表"""
def create_excel_if_not_exists(filename):
    """创建Excel文件和表头"""
    if not os.path.exists(filename):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "houses"
        headers = [
            '标题', '地区', '户型', '面积', '朝向', '装修', '楼层', '建立时间',
            '房子类型', '标签', '总价', '单价', '关注人数', '发布时间', '详情页'
        ]
        ws.append(headers)
        wb.save(filename)
def insert_data_to_excel(house_info, filename, existing_hrefs):
    """插入数据到Excel文件"""
    wb = openpyxl.load_workbook(filename)
    ws = wb.active
    # 避免重复写入
    if house_info['详情页'] in existing_hrefs:
        return False
    row = [
        house_info['标题'], house_info['地区'], house_info['户型'], house_info['面积'], house_info['朝向'],
        house_info['装修'], house_info['楼层'], house_info['建立时间'], house_info['房子类型'],
        house_info['标签'], house_info['总价'], house_info['单价'], house_info['关注人数'],
        house_info['发布时间'], house_info['详情页']
    ]
    ws.append(row)
    wb.save(filename)
    return True
def load_existing_hrefs_from_excel(filename):
    """从Excel加载已存在的详情页链接"""
    if not os.path.exists(filename):
        return set()
    wb = openpyxl.load_workbook(filename)
    ws = wb.active
    hrefs = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and len(row) >= 15:
            hrefs.add(row[14])
    return hrefs
def main():
    excel_file = os.path.join('..', 'data', 'result.xlsx') if not os.path.exists('data/result.xlsx') else 'data/result.xlsx'
    create_excel_if_not_exists(excel_file)
    existing_hrefs = load_existing_hrefs_from_excel(excel_file)

    for page in range(1, 100):
        logging.info(f"正在爬取第 {page} 页数据...")
        page_data_written = False
        for house_info in scrape_page(page):
            if house_info:
                success = insert_data_to_excel(house_info, excel_file, existing_hrefs)
                if success:
                    logging.info(f"成功写入数据: {house_info['标题']}")
                    existing_hrefs.add(house_info['详情页'])
                    page_data_written = True
                    # 随机延迟防止被封
        delay = random.uniform(*CONFIG['delay_range'])
        print(f"等待 {delay:.1f} 秒后继续...")
        time.sleep(delay)

        if not page_data_written:
            logging.warning(f"第 {page} 页没有数据被写入")

        time.sleep(1)
if __name__ == '__main__':
    main()