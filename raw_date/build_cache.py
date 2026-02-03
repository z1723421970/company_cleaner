import os
import csv
import pickle

def standardize_geo(geo_name):
    """(复制过来的标准化逻辑)"""
    if not geo_name: return ""
    name = str(geo_name).strip()
    # 硬编码后缀，保证独立运行
    suffixes = ["维吾尔自治区", "回族自治区", "壮族自治区", "自治区", "自治州", 
                "特别行政区", "省", "市", "地区", "盟", "区", "县"]
    for suffix in suffixes:
        if name.endswith(suffix) and len(name) > len(suffix):
            return name[:-len(suffix)]
    return name

def build():
    # 1. 获取当前脚本所在的文件夹: .../company_cleaner/raw_date
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 2. 获取上一级目录 (项目根目录): .../company_cleaner
    project_root = os.path.dirname(current_dir)
    # 3. 拼接目标路径: .../company_cleaner/company_cleaner
    target_dir = os.path.join(project_root, 'company_cleaner')

    csv_path = os.path.join(current_dir, '2022.csv')
    pkl_path = os.path.join(target_dir, 'geo_data.pkl') # 目标文件
    
    if not os.path.exists(csv_path):
        print("❌ 找不到 2022.csv")
        return

    print("🔄 正在读取 CSV 并计算简称...")
    geo_set = set()
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 2:
                name = row[1].strip()
                if not name: continue
                
                # 1. 存全称
                geo_set.add(name)
                # 2. 存简称 (这里计算完，以后就不用算了)
                short = standardize_geo(name)
                if len(short) >= 2:
                    geo_set.add(short)
    
    print(f"✅ 处理完成！共生成 {len(geo_set)} 个地名索引。")
    print(geo_set)
    # 存为二进制 Pickle
    print("💾 正在保存为 geo_data.pkl ...")
    with open(pkl_path, 'wb') as f:
        pickle.dump(geo_set, f)
    print("🚀 完成！现在读取速度将提升 10 倍以上。")

if __name__ == '__main__':
    build()