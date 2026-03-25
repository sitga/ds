import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
import os
from datetime import datetime

# 设置中文字体
rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False

class SalesAnalyzer:
    def __init__(self, output_dir='output'):
        self.df = None
        self.output_dir = output_dir
        self._create_output_dirs()
        
    def _create_output_dirs(self):
        """创建输出目录"""
        dirs = ['charts', 'reports']
        for d in dirs:
            os.makedirs(os.path.join(self.output_dir, d), exist_ok=True)
    
    def load_data(self, file_path):
        """加载数据，支持Excel和CSV格式"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
            
        file_ext = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_ext in ['.xlsx', '.xls']:
                self.df = pd.read_excel(file_path, engine='openpyxl')
            elif file_ext == '.csv':
                self.df = pd.read_csv(file_path, encoding='utf-8-sig')
            else:
                raise ValueError(f"不支持的文件格式: {file_ext}")
            
            print(f"数据加载成功，共 {len(self.df)} 条记录")
            self._standardize_columns()
            return True
        except Exception as e:
            print(f"数据加载失败: {str(e)}")
            return False
    
    def _standardize_columns(self):
        """标准化列名"""
        column_mapping = {
            '订单号': 'order_id',
            '用户ID': 'user_id',
            '用户id': 'user_id',
            '商品类别': 'category',
            '下单时间': 'order_time',
            '支付金额': 'amount',
            '销量': 'quantity',
            '省份': 'province',
            '支付方式': 'payment_method'
        }
        self.df.rename(columns=column_mapping, inplace=True)
        
        required_columns = ['order_id', 'user_id', 'category', 'order_time', 
                          'amount', 'quantity', 'province', 'payment_method']
        missing_cols = [col for col in required_columns if col not in self.df.columns]
        if missing_cols:
            raise ValueError(f"缺少必要字段: {missing_cols}")
    
    def clean_data(self):
        """数据清洗：处理缺失值、异常值、重复值"""
        if self.df is None:
            raise ValueError("请先加载数据")
            
        initial_count = len(self.df)
        
        # 处理重复值
        duplicates = self.df.duplicated(subset=['order_id']).sum()
        if duplicates > 0:
            self.df = self.df.drop_duplicates(subset=['order_id'], keep='first')
            print(f"移除重复订单: {duplicates} 条")
        
        # 处理缺失值
        missing_before = self.df.isnull().sum().sum()
        if missing_before > 0:
            # 数值列用中位数填充
            numeric_cols = ['amount', 'quantity']
            for col in numeric_cols:
                if col in self.df.columns:
                    self.df[col] = self.df[col].fillna(self.df[col].median())
            
            # 分类列用众数填充
            cat_cols = ['category', 'province', 'payment_method']
            for col in cat_cols:
                if col in self.df.columns:
                    self.df[col] = self.df[col].fillna(self.df[col].mode()[0])
            
            # 删除剩余缺失值
            self.df = self.df.dropna(subset=['order_id', 'user_id', 'order_time'])
            missing_after = self.df.isnull().sum().sum()
            print(f"处理缺失值: {missing_before - missing_after} 个")
        
        # 转换时间格式
        self.df['order_time'] = pd.to_datetime(self.df['order_time'], errors='coerce')
        self.df = self.df.dropna(subset=['order_time'])
        
        # 处理异常值
        # 支付金额和销量不能为负或过大（3倍IQR）
        for col in ['amount', 'quantity']:
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower = max(0, Q1 - 3 * IQR)
            upper = Q3 + 3 * IQR
            outliers = ((self.df[col] < lower) | (self.df[col] > upper)).sum()
            if outliers > 0:
                self.df = self.df[(self.df[col] >= lower) & (self.df[col] <= upper)]
                print(f"处理{col}异常值: {outliers} 条")
        
        final_count = len(self.df)
        print(f"数据清洗完成，剩余 {final_count} 条记录（移除 {initial_count - final_count} 条）")
        
        # 提取时间特征
        self.df['date'] = self.df['order_time'].dt.date
        self.df['year'] = self.df['order_time'].dt.year
        self.df['month'] = self.df['order_time'].dt.month
        self.df['week'] = self.df['order_time'].dt.isocalendar().week
        self.df['day_of_week'] = self.df['order_time'].dt.dayofweek
        self.df['hour'] = self.df['order_time'].dt.hour
        self.df['year_month'] = self.df['order_time'].dt.strftime('%Y-%m')
        
        return self.df
    
    # ==================== 时间维度分析 ====================
    def analyze_by_time(self):
        """时间维度分析：日/周/月销售趋势、高峰时段统计"""
        if self.df is None:
            raise ValueError("请先加载并清洗数据")
            
        results = {}
        
        # 日销售趋势
        daily_sales = self.df.groupby('date').agg({
            'amount': 'sum',
            'quantity': 'sum',
            'order_id': 'count'
        }).rename(columns={'order_id': 'orders'})
        daily_sales.index = pd.to_datetime(daily_sales.index)
        results['daily'] = daily_sales
        
        # 月销售趋势
        monthly_sales = self.df.groupby('year_month').agg({
            'amount': 'sum',
            'quantity': 'sum',
            'order_id': 'count'
        }).rename(columns={'order_id': 'orders'})
        results['monthly'] = monthly_sales
        
        # 周销售趋势
        weekly_sales = self.df.groupby(['year', 'week']).agg({
            'amount': 'sum',
            'quantity': 'sum',
            'order_id': 'count'
        }).rename(columns={'order_id': 'orders'})
        results['weekly'] = weekly_sales
        
        # 星期分布
        weekday_map = {0: '周一', 1: '周二', 2: '周三', 3: '周四', 4: '周五', 5: '周六', 6: '周日'}
        weekday_sales = self.df.groupby('day_of_week').agg({
            'amount': ['sum', 'mean'],
            'quantity': 'sum',
            'order_id': 'count'
        })
        weekday_sales.index = weekday_sales.index.map(weekday_map)
        results['weekday'] = weekday_sales
        
        # 高峰时段（按小时）
        hour_sales = self.df.groupby('hour').agg({
            'amount': 'sum',
            'quantity': 'sum',
            'order_id': 'count'
        }).rename(columns={'order_id': 'orders'})
        results['hourly'] = hour_sales
        
        # 高峰时段分析
        peak_hour = hour_sales['orders'].idxmax()
        peak_hour_orders = hour_sales['orders'].max()
        results['peak_hour'] = {
            'hour': peak_hour,
            'orders': peak_hour_orders,
            'amount': hour_sales.loc[peak_hour, 'amount']
        }
        
        print("时间维度分析完成")
        return results
    
    # ==================== 商品维度分析 ====================
    def analyze_by_product(self):
        """商品维度分析：类别销量/销售额排行、热销/滞销商品识别"""
        if self.df is None:
            raise ValueError("请先加载并清洗数据")
            
        results = {}
        
        # 商品类别销售统计
        category_stats = self.df.groupby('category').agg({
            'amount': ['sum', 'mean'],
            'quantity': 'sum',
            'order_id': 'count',
            'user_id': 'nunique'
        }).round(2)
        category_stats.columns = ['销售额', '客单价', '销量', '订单数', '购买人数']
        category_stats = category_stats.sort_values('销售额', ascending=False)
        results['category_stats'] = category_stats
        
        # 销售额占比
        total_amount = category_stats['销售额'].sum()
        category_stats['销售额占比'] = (category_stats['销售额'] / total_amount * 100).round(2)
        
        # 热销/滞销识别（按销量）
        # 这里假设每个category代表一类商品
        sorted_by_quantity = category_stats.sort_values('销量', ascending=False)
        results['top_categories'] = sorted_by_quantity.head(5)
        results['bottom_categories'] = sorted_by_quantity.tail(3)
        
        print("商品维度分析完成")
        return results
    
    # ==================== 用户维度分析 ====================
    def analyze_by_user(self):
        """用户维度分析：省份消费分布、客单价计算"""
        if self.df is None:
            raise ValueError("请先加载并清洗数据")
            
        results = {}
        
        # 省份消费分布
        province_stats = self.df.groupby('province').agg({
            'amount': ['sum', 'mean'],
            'quantity': 'sum',
            'order_id': 'count',
            'user_id': 'nunique'
        }).round(2)
        province_stats.columns = ['销售额', '客单价', '销量', '订单数', '用户数']
        province_stats = province_stats.sort_values('销售额', ascending=False)
        results['province_stats'] = province_stats
        
        # 整体客单价
        overall_avg = self.df['amount'].mean().round(2)
        results['overall_avg_order'] = overall_avg
        
        # 用户购买次数分布
        user_purchase_freq = self.df.groupby('user_id')['order_id'].count().value_counts()
        results['user_purchase_freq'] = user_purchase_freq
        
        # RFM基础分析
        user_stats = self.df.groupby('user_id').agg({
            'order_time': 'max',  # 最近购买时间
            'order_id': 'count',  # 购买频率
            'amount': 'sum'       # 购买总金额
        }).rename(columns={'order_time': 'last_purchase', 'order_id': 'frequency', 'amount': 'monetary'})
        
        # 计算活跃天数
        latest_date = self.df['order_time'].max()
        user_stats['recency'] = (latest_date - user_stats['last_purchase']).dt.days
        results['user_rfm'] = user_stats
        
        print("用户维度分析完成")
        return results
    
    # ==================== 交易维度分析 ====================
    def analyze_by_transaction(self):
        """交易维度分析：支付方式占比、转化率、复购率"""
        if self.df is None:
            raise ValueError("请先加载并清洗数据")
            
        results = {}
        
        # 支付方式统计
        payment_stats = self.df.groupby('payment_method').agg({
            'amount': ['sum', 'mean', 'count'],
            'user_id': 'nunique'
        }).round(2)
        payment_stats.columns = ['支付金额', '笔均金额', '支付笔数', '用户数']
        payment_stats['金额占比'] = (payment_stats['支付金额'] / payment_stats['支付金额'].sum() * 100).round(2)
        payment_stats = payment_stats.sort_values('支付金额', ascending=False)
        results['payment_stats'] = payment_stats
        
        # 复购率计算
        # 复购用户：购买次数 >= 2的用户
        user_order_counts = self.df.groupby('user_id')['order_id'].count()
        total_users = len(user_order_counts)
        repeat_users = sum(user_order_counts >= 2)
        repeat_rate = (repeat_users / total_users * 100) if total_users > 0 else 0
        results['repeat_rate'] = {
            'total_users': total_users,
            'repeat_users': repeat_users,
            'repeat_rate': round(repeat_rate, 2)
        }
        
        # 购买频次分布
        purchase_distribution = user_order_counts.value_counts().sort_index()
        results['purchase_distribution'] = purchase_distribution
        
        # 平均购买间隔
        user_purchase_dates = self.df.groupby('user_id')['order_time'].apply(list)
        intervals = []
        for dates in user_purchase_dates:
            if len(dates) >= 2:
                sorted_dates = sorted(dates)
                for i in range(1, len(sorted_dates)):
                    interval = (sorted_dates[i] - sorted_dates[i-1]).days
                    intervals.append(interval)
        avg_interval = np.mean(intervals).round(2) if intervals else 0
        results['avg_purchase_interval'] = avg_interval
        
        print("交易维度分析完成")
        return results
    
    # ==================== 可视化模块 ====================
    def create_charts(self, time_results, product_results, user_results, trans_results):
        """生成所有可视化图表"""
        if self.df is None:
            raise ValueError("请先加载并清洗数据")
            
        chart_dir = os.path.join(self.output_dir, 'charts')
        
        # 1. 销售趋势图（折线图）
        self._plot_sales_trend(time_results['daily'], chart_dir)
        
        # 2. 月销售额柱状图
        self._plot_monthly_sales(time_results['monthly'], chart_dir)
        
        # 3. 商品类别销售额占比饼图
        self._plot_category_pie(product_results['category_stats'], chart_dir)
        
        # 4. 省份消费分布柱状图
        self._plot_province_sales(user_results['province_stats'], chart_dir)
        
        # 5. 时段分布折线图
        self._plot_hourly_trend(time_results['hourly'], chart_dir)
        
        # 6. 支付方式占比饼图
        self._plot_payment_pie(trans_results['payment_stats'], chart_dir)
        
        # 7. 星期分布柱状图
        self._plot_weekday_sales(time_results['weekday'], chart_dir)
        
        # 8. 热销商品柱状图
        self._plot_top_categories(product_results['top_categories'], chart_dir)
        
        print(f"所有图表已保存至 {chart_dir}")
    
    def _plot_sales_trend(self, daily_data, save_dir):
        """绘制日销售趋势折线图"""
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        ax1.plot(daily_data.index, daily_data['amount'], 'b-', linewidth=2, label='销售额')
        ax1.set_xlabel('日期')
        ax1.set_ylabel('销售额（元）', color='b')
        ax1.tick_params(axis='y', labelcolor='b')
        
        ax2 = ax1.twinx()
        ax2.plot(daily_data.index, daily_data['orders'], 'r-', linewidth=1, alpha=0.6, label='订单数')
        ax2.set_ylabel('订单数', color='r')
        ax2.tick_params(axis='y', labelcolor='r')
        
        plt.title('销售趋势图')
        fig.tight_layout()
        plt.xticks(rotation=45)
        
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        plt.savefig(os.path.join(save_dir, '销售趋势图.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_monthly_sales(self, monthly_data, save_dir):
        """绘制月销售额柱状图"""
        plt.figure(figsize=(10, 6))
        monthly_data['amount'].plot(kind='bar', color='#1f77b4')
        plt.title('月销售额统计')
        plt.xlabel('月份')
        plt.ylabel('销售额（元）')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '月销售额统计.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_category_pie(self, category_data, save_dir):
        """绘制商品类别销售额占比饼图"""
        plt.figure(figsize=(14, 10))
        labels = category_data.index
        sizes = category_data['销售额']
        
        # 计算百分比用于图例
        total = sizes.sum()
        percentages = [f'{(size/total*100):.1f}%' for size in sizes]
        
        # 创建图例标签（包含类别和百分比）
        legend_labels = [f'{label}\n({pct})' for label, pct in zip(labels, percentages)]
        
        # 只在饼图上显示百分比，类别名称放在图例中
        def my_autopct(pct):
            return f'{pct:.1f}%' if pct > 2 else ''
        
        # 调整饼图位置，为图例留出空间
        wedges, texts, autotexts = plt.pie(
            sizes, 
            autopct=my_autopct, 
            startangle=90,
            labeldistance=1.1,
            pctdistance=0.8
        )
        
        # 设置百分比文字样式
        for autotext in autotexts:
            autotext.set_fontsize(8)
            autotext.set_weight('bold')
        
        plt.axis('equal')
        plt.title('商品类别销售额占比', fontsize=14, pad=20)
        
        # 添加图例在右侧
        plt.legend(
            wedges, 
            legend_labels,
            loc="center left",
            bbox_to_anchor=(1.0, 0.5),
            fontsize=10
        )
        
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '商品类别占比.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_province_sales(self, province_data, save_dir):
        """绘制省份消费分布柱状图（前15个省份）"""
        plt.figure(figsize=(12, 8))
        top_provinces = province_data.head(15)
        top_provinces['销售额'].plot(kind='barh', color='#2ca02c')
        plt.title('省份消费分布（前15）')
        plt.xlabel('销售额（元）')
        plt.ylabel('省份')
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '省份消费分布.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_hourly_trend(self, hourly_data, save_dir):
        """绘制时段分布折线图"""
        plt.figure(figsize=(10, 6))
        hourly_data['orders'].plot(kind='line', marker='o', color='#ff7f0e')
        plt.title('时段订单分布')
        plt.xlabel('小时')
        plt.ylabel('订单数')
        plt.xticks(range(0, 24))
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '时段订单分布.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_payment_pie(self, payment_data, save_dir):
        """绘制支付方式占比饼图"""
        plt.figure(figsize=(12, 8))
        labels = payment_data.index
        sizes = payment_data['支付金额']
        
        # 计算百分比用于图例
        total = sizes.sum()
        percentages = [f'{(size/total*100):.1f}%' for size in sizes]
        
        # 创建图例标签（包含支付方式和百分比）
        legend_labels = [f'{label}\n({pct})' for label, pct in zip(labels, percentages)]
        
        # 调整饼图位置，为图例留出空间
        wedges, texts, autotexts = plt.pie(
            sizes, 
            autopct='%1.1f%%', 
            startangle=90,
            labeldistance=1.1,
            pctdistance=0.8
        )
        
        # 设置百分比文字样式
        for autotext in autotexts:
            autotext.set_fontsize(10)
            autotext.set_weight('bold')
        
        plt.axis('equal')
        plt.title('支付方式金额占比', fontsize=14, pad=20)
        
        # 添加图例在右侧
        plt.legend(
            wedges, 
            legend_labels,
            loc="center left",
            bbox_to_anchor=(1.0, 0.5),
            fontsize=11
        )
        
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '支付方式占比.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_weekday_sales(self, weekday_data, save_dir):
        """绘制星期分布柱状图"""
        plt.figure(figsize=(10, 6))
        weekday_amounts = weekday_data['amount']['sum']
        weekday_amounts.plot(kind='bar', color='#9467bd')
        plt.title('星期销售分布')
        plt.xlabel('星期')
        plt.ylabel('销售额（元）')
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '星期销售分布.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_top_categories(self, top_categories, save_dir):
        """绘制热销商品类别柱状图"""
        plt.figure(figsize=(10, 6))
        top_categories['销售额'].plot(kind='bar', color='#d62728')
        plt.title('热销商品类别TOP5')
        plt.xlabel('商品类别')
        plt.ylabel('销售额（元）')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(os.path.join(save_dir, '热销商品类别.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # ==================== 分析报告生成 ====================
    def generate_report(self, time_results, product_results, user_results, trans_results):
        """生成文字版销售分析报告"""
        if self.df is None:
            raise ValueError("请先加载并清洗数据")
            
        report_dir = os.path.join(self.output_dir, 'reports')
        
        # 计算核心指标
        total_sales = self.df['amount'].sum().round(2)
        total_orders = self.df['order_id'].nunique()
        total_users = self.df['user_id'].nunique()
        avg_order_value = self.df['amount'].mean().round(2)
        
        # 时间范围
        start_date = self.df['order_time'].min().strftime('%Y-%m-%d')
        end_date = self.df['order_time'].max().strftime('%Y-%m-%d')
        
        report_content = f"""
================================================================================
                        电商销售数据分析报告
================================================================================

【统计周期】
{start_date} 至 {end_date}

【核心指标汇总】
- 总销售额：¥{total_sales:,.2f}
- 总订单数：{total_orders} 单
- 总用户数：{total_users} 人
- 客单价：¥{avg_order_value:.2f}
- 复购率：{trans_results['repeat_rate']['repeat_rate']}%

================================================================================
                        一、时间维度分析
================================================================================

1. 销售趋势
   - 最高销售日：{time_results['daily']['amount'].idxmax().strftime('%Y-%m-%d')}
     销售额：¥{time_results['daily']['amount'].max():,.2f}
   - 最低销售日：{time_results['daily']['amount'].idxmin().strftime('%Y-%m-%d')}
     销售额：¥{time_results['daily']['amount'].min():,.2f}

2. 高峰时段
   - 订单高峰时段：{time_results['peak_hour']['hour']}:00 - {time_results['peak_hour']['hour']+1}:00
   - 该时段订单数：{time_results['peak_hour']['orders']} 单
   - 该时段销售额：¥{time_results['peak_hour']['amount']:,.2f}

3. 星期分布
   - 最佳销售日：{time_results['weekday']['amount']['sum'].idxmax()}
   - 最差销售日：{time_results['weekday']['amount']['sum'].idxmin()}

================================================================================
                        二、商品维度分析
================================================================================

1. 商品类别销售排行
"""
        # 添加商品类别排行
        for idx, (category, row) in enumerate(product_results['category_stats'].head(5).iterrows(), 1):
            report_content += f"   {idx}. {category}：销售额¥{row['销售额']:,.2f}，占比{row['销售额占比']}%\n"
        
        report_content += f"""
2. 热销商品类别TOP5
"""
        for idx, category in enumerate(product_results['top_categories'].index, 1):
            report_content += f"   {idx}. {category}\n"
        
        report_content += f"""
3. 需关注商品类别（销量后3位）
"""
        for idx, category in enumerate(product_results['bottom_categories'].index, 1):
            report_content += f"   {idx}. {category}\n"

        report_content += f"""
================================================================================
                        三、用户维度分析
================================================================================

1. 区域消费分布TOP5
"""
        for idx, (province, row) in enumerate(user_results['province_stats'].head(5).iterrows(), 1):
            report_content += f"   {idx}. {province}：销售额¥{row['销售额']:,.2f}，用户数{row['用户数']}人\n"
        
        report_content += f"""
2. 用户特征
   - 客单价：¥{user_results['overall_avg_order']:.2f}
   - 单次购买用户：{trans_results['repeat_rate']['total_users'] - trans_results['repeat_rate']['repeat_users']} 人
   - 复购用户：{trans_results['repeat_rate']['repeat_users']} 人

================================================================================
                        四、交易维度分析
================================================================================

1. 支付方式
"""
        for idx, (method, row) in enumerate(trans_results['payment_stats'].iterrows(), 1):
            report_content += f"   {idx}. {method}：金额占比{row['金额占比']}%，笔均¥{row['笔均金额']:.2f}\n"
        
        report_content += f"""
2. 用户粘性
   - 复购率：{trans_results['repeat_rate']['repeat_rate']}%
"""
        if trans_results['avg_purchase_interval'] > 0:
            report_content += f"   - 平均购买间隔：{trans_results['avg_purchase_interval']} 天\n"
        
        report_content += f"""
================================================================================
                        五、运营建议
================================================================================
"""
        
        # 智能生成建议
        peak_hour = time_results['peak_hour']['hour']
        report_content += f"""
1. 时段优化建议
   - 每日 {peak_hour}:00-{peak_hour+1}:00 是订单高峰，建议在此期间：
     * 确保服务器和支付系统稳定
     * 可适当推出限时促销活动
     * 确保客服在线响应

2. 商品运营建议
   - 重点推广热销商品：{', '.join(product_results['top_categories'].index[:3])}
   - 关注滞销商品：{', '.join(product_results['bottom_categories'].index)}
     * 可考虑捆绑销售或打折促销
     * 分析滞销原因，优化供应链

3. 用户运营建议
   - 高消费省份重点维护：{', '.join(user_results['province_stats'].head(3).index)}
   - 提升复购率建议：
     * 建立会员积分体系
     * 定期推送个性化优惠券
     * 针对单次购买用户进行召回营销

4. 支付优化建议
   - 主流支付方式确保稳定：{', '.join(trans_results['payment_stats'].head(2).index)}
   - 可考虑推出支付优惠（如：XXX支付立减），引导用户使用低成本渠道

5. 营销活动建议
   - 建议在 {time_results['weekday']['amount']['sum'].idxmin()} 推出专属活动，拉动低峰销量
   - 结合月度销售趋势，在销售淡季开展主题营销活动

================================================================================
                            报告结束
================================================================================
"""
        
        # 保存报告
        report_path = os.path.join(report_dir, '销售分析报告.txt')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"分析报告已保存至 {report_path}")
        
        # 同时输出到控制台
        print("\n" + "="*60)
        print("核心指标概览")
        print("="*60)
        print(f"总销售额: ¥{total_sales:,.2f}")
        print(f"总订单数: {total_orders} 单")
        print(f"总用户数: {total_users} 人")
        print(f"客单价: ¥{avg_order_value:.2f}")
        print(f"复购率: {trans_results['repeat_rate']['repeat_rate']}%")
        print("="*60)
        
        return report_content