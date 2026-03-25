#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
创建示例销售数据文件
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_sample_data(output_dir='sample_data'):
    """创建示例销售数据"""
    os.makedirs(output_dir, exist_ok=True)
    
    # 随机种子
    np.random.seed(42)
    
    # 数据参数
    num_records = 5000
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2023, 12, 31)
    
    # 类别列表
    categories = [
        '手机数码', '电脑办公', '家用电器', '服装鞋帽', '食品饮料',
        '美妆护肤', '母婴用品', '家居家装', '运动户外', '图书音像'
    ]
    
    # 省份列表
    provinces = [
        '广东省', '浙江省', '江苏省', '上海市', '北京市',
        '山东省', '四川省', '河南省', '湖北省', '福建省',
        '湖南省', '辽宁省', '陕西省', '重庆市', '安徽省',
        '广西壮族自治区', '江西省', '黑龙江省', '河北省', '山西省'
    ]
    
    # 支付方式
    payment_methods = ['微信支付', '支付宝', '银行卡', '信用卡']
    
    # 生成数据
    data = []
    
    for i in range(num_records):
        # 随机日期
        delta = end_date - start_date
        random_days = np.random.randint(0, delta.days)
        random_hours = np.random.randint(8, 23)  # 8点到23点下单
        random_minutes = np.random.randint(0, 60)
        order_time = start_date + timedelta(days=random_days, hours=random_hours, minutes=random_minutes)
        
        # 用户ID (有些用户会重复购买)
        if np.random.random() < 0.3:  # 30%概率是复购用户
            user_id = np.random.randint(10001, 10001 + int(num_records * 0.3))
        else:
            user_id = np.random.randint(10001, 10001 + num_records)
        
        # 商品类别权重
        category_weights = np.array([0.15, 0.12, 0.10, 0.15, 0.12, 0.10, 0.08, 0.06, 0.07, 0.05])
        category_weights = category_weights / category_weights.sum()  # 归一化
        category = np.random.choice(categories, p=category_weights)
        
        # 省份权重
        province_weights = np.array([
            0.12, 0.10, 0.10, 0.08, 0.08, 0.07, 0.06, 0.06, 0.05, 0.05,
            0.04, 0.04, 0.03, 0.03, 0.03, 0.02, 0.02, 0.02, 0.02, 0.01
        ])
        province_weights = province_weights / province_weights.sum()  # 归一化
        province = np.random.choice(provinces, p=province_weights)
        
        # 支付方式权重
        payment_weights = np.array([0.45, 0.40, 0.10, 0.05])
        payment_weights = payment_weights / payment_weights.sum()  # 归一化
        payment_method = np.random.choice(payment_methods, p=payment_weights)
        
        # 销量
        quantity = np.random.randint(1, 5)
        
        # 支付金额（根据类别有不同的价格区间）
        base_price_map = {
            '手机数码': (2000, 6000),
            '电脑办公': (3000, 8000),
            '家用电器': (1000, 5000),
            '服装鞋帽': (100, 500),
            '食品饮料': (20, 200),
            '美妆护肤': (50, 500),
            '母婴用品': (100, 800),
            '家居家装': (200, 1000),
            '运动户外': (100, 1000),
            '图书音像': (20, 100)
        }
        min_price, max_price = base_price_map.get(category, (50, 500))
        unit_price = np.random.uniform(min_price, max_price)
        amount = round(unit_price * quantity, 2)
        
        # 添加一些异常值和缺失值用于测试
        if np.random.random() < 0.01:  # 1%异常值
            amount = amount * 10
        
        record = {
            '订单号': f'ORD{1000001 + i}',
            '用户ID': user_id,
            '商品类别': category,
            '下单时间': order_time,
            '支付金额': amount,
            '销量': quantity,
            '省份': province,
            '支付方式': payment_method
        }
        data.append(record)
    
    # 转换为DataFrame
    df = pd.DataFrame(data)
    
    # 添加一些缺失值
    mask = np.random.choice([True, False], size=len(df), p=[0.02, 0.98])
    df.loc[mask, '支付金额'] = None
    
    # 添加一些重复数据
    duplicates = df.sample(n=50)
    df = pd.concat([df, duplicates], ignore_index=True)
    
    # 打乱顺序
    df = df.sample(frac=1).reset_index(drop=True)
    
    # 保存为Excel和CSV
    excel_path = os.path.join(output_dir, 'sales_data.xlsx')
    csv_path = os.path.join(output_dir, 'sales_data.csv')
    
    df.to_excel(excel_path, index=False, engine='openpyxl')
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    
    print(f"示例数据已创建:")
    print(f"  - Excel: {excel_path}")
    print(f"  - CSV: {csv_path}")
    print(f"  - 记录数: {len(df)}")
    
    return df

if __name__ == "__main__":
    create_sample_data()