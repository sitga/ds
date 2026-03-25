import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def generate_sample_data(num_records=2000, output_dir='data'):
    np.random.seed(42)
    random.seed(42)
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    order_ids = [f'ORD{str(i).zfill(6)}' for i in range(1, num_records + 1)]
    user_ids = [f'U{str(np.random.randint(1, 301)).zfill(4)}' for _ in range(num_records)]
    
    categories = ['电子产品', '服装鞋帽', '食品饮料', '家居用品', '美妆护肤', '运动户外', '图书文具', '母婴用品']
    category_weights = [0.15, 0.20, 0.18, 0.12, 0.10, 0.08, 0.09, 0.08]
    
    product_categories = np.random.choice(categories, num_records, p=category_weights)
    
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 12, 31)
    date_range = (end_date - start_date).days
    
    order_times = [start_date + timedelta(
        days=np.random.randint(0, date_range),
        hours=np.random.randint(0, 24),
        minutes=np.random.randint(0, 60)
    ) for _ in range(num_records)]
    order_times.sort()
    
    price_ranges = {
        '电子产品': (500, 8000),
        '服装鞋帽': (50, 800),
        '食品饮料': (10, 200),
        '家居用品': (30, 1500),
        '美妆护肤': (50, 600),
        '运动户外': (80, 2000),
        '图书文具': (10, 150),
        '母婴用品': (30, 500)
    }
    
    amounts = []
    quantities = []
    for cat in product_categories:
        low, high = price_ranges[cat]
        qty = np.random.choice([1, 1, 1, 2, 2, 3, 4, 5], p=[0.3, 0.2, 0.15, 0.15, 0.1, 0.05, 0.03, 0.02])
        unit_price = np.random.uniform(low, high)
        amounts.append(round(unit_price * qty, 2))
        quantities.append(qty)
    
    provinces = ['广东', '江苏', '浙江', '山东', '河南', '四川', '湖北', '湖南', '河北', '福建',
                 '安徽', '北京', '上海', '陕西', '江西', '重庆', '辽宁', '云南', '广西', '山西']
    province_weights = [0.12, 0.10, 0.10, 0.08, 0.07, 0.06, 0.06, 0.05, 0.05, 0.05,
                        0.04, 0.04, 0.04, 0.03, 0.02, 0.02, 0.02, 0.02, 0.02, 0.01]
    
    province_list = np.random.choice(provinces, num_records, p=province_weights)
    
    payment_methods = ['微信支付', '支付宝', '银行卡', '信用卡', '货到付款']
    payment_weights = [0.35, 0.35, 0.10, 0.12, 0.08]
    payments = np.random.choice(payment_methods, num_records, p=payment_weights)
    
    df = pd.DataFrame({
        '订单号': order_ids,
        '用户ID': user_ids,
        '商品类别': product_categories,
        '下单时间': order_times,
        '支付金额': amounts,
        '销量': quantities,
        '省份': province_list,
        '支付方式': payments
    })
    
    num_missing = int(num_records * 0.02)
    for col in ['支付金额', '省份', '支付方式']:
        missing_idx = np.random.choice(df.index, num_missing, replace=False)
        df.loc[missing_idx, col] = np.nan
    
    num_duplicates = int(num_records * 0.01)
    duplicate_idx = np.random.choice(df.index, num_duplicates, replace=False)
    duplicates = df.loc[duplicate_idx].copy()
    df = pd.concat([df, duplicates], ignore_index=True)
    
    num_outliers = int(num_records * 0.005)
    outlier_idx = np.random.choice(df.index, num_outliers, replace=False)
    df.loc[outlier_idx, '支付金额'] = df.loc[outlier_idx, '支付金额'] * np.random.uniform(10, 50)
    
    csv_path = os.path.join(output_dir, 'sales_data.csv')
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f'CSV文件已生成: {csv_path}')
    
    excel_path = os.path.join(output_dir, 'sales_data.xlsx')
    df.to_excel(excel_path, index=False)
    print(f'Excel文件已生成: {excel_path}')
    
    print(f'\n数据概览:')
    print(f'总记录数: {len(df)}')
    print(f'时间范围: {df["下单时间"].min()} 至 {df["下单时间"].max()}')
    print(f'缺失值统计:')
    print(df.isnull().sum())
    
    return df

if __name__ == '__main__':
    generate_sample_data()
