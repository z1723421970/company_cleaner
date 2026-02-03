import pandas as pd
import os
import pickle

# 全局单例
_GLOBAL_CLEANER = None

class CompanyCleaner:
    def __init__(self):
        # 1. 定义杂词 (长词在前)
        self.stopwords = [
            "股份有限", "集团有限", "有限责任", "有限", "责任", 
            "股份", "公司", "（集团）", "(集团)", "集团", 
            "厂", " "
        ]
        
        # 2. 定义括号
        self.brackets = ["（", "）", "(", ")"]

        # 3. 地理后缀
        self.geo_suffixes = [
            "维吾尔自治区", "回族自治区", "壮族自治区", "自治区", "自治州", 
            "特别行政区", "省", "市", "地区", "盟", "区", "县"
        ]
        
        # 4. 加载地名库 (仅限 Pickle 极速模式)
        self.geo_db = self._load_geo_db()

    def _load_geo_db(self):
        """仅加载二进制缓存 geo_data.pkl"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        pkl_path = os.path.join(current_dir, 'geo_data.pkl')
        
        if os.path.exists(pkl_path):
            try:
                with open(pkl_path, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                print(f"❌ 缓存文件损坏: {e}")
        else:
            # 只有在真正用到 auto_remove_geo=True 时，空的 geo_db 才会导致警告
            pass 
        
        return set()

    def _standardize_geo(self, geo_name: str) -> str:
        """标准化地名 (例如：四川省 -> 四川)"""
        if not geo_name:
            return ""
        name = str(geo_name).strip()
        for suffix in self.geo_suffixes:
            if name.endswith(suffix) and len(name) > len(suffix):
                return name[:-len(suffix)]
        return name

    def clean_logic(self, name: str, province=None, city=None, district=None, auto_remove_geo=False) -> str:
        """核心清洗逻辑"""
        if pd.isna(name) or name == "":
            return ""
        
        clean_name = str(name).strip()

        # 1. 去除杂词
        for word in self.stopwords:
            clean_name = clean_name.replace(word, "")
        for bracket in self.brackets:
            clean_name = clean_name.replace(bracket, "")

        # 2. 精准去除传入的省市区
        geo_inputs = [province, city, district]
        for geo in geo_inputs:
            std_geo = self._standardize_geo(geo)
            if std_geo and len(std_geo) > 1:
                clean_name = clean_name.replace(std_geo, "")

        # 3. 自动去除开头的地名 (利用 Pickle 库)
        if auto_remove_geo:
            if not self.geo_db:
                print("⚠️ 警告: 未找到地名库 (geo_data.pkl)，自动去地名失败。请运行 build_cache.py。")
            else:
                for length in [5, 4, 3, 2]:
                    if len(clean_name) <= length:
                        continue
                    prefix = clean_name[:length]
                    if prefix in self.geo_db:
                        clean_name = clean_name[length:]
                        break 

        # 4. 兜底去除通用后缀
        force_remove_chars = ["省", "市", "区", "县", "自治区", "自治州"]
        for char in force_remove_chars:
             clean_name = clean_name.replace(char, "")

        return clean_name

# ==========================================
#  对外接口
# ==========================================

def get_cleaner_instance():
    global _GLOBAL_CLEANER
    if _GLOBAL_CLEANER is None:
        _GLOBAL_CLEANER = CompanyCleaner()
    return _GLOBAL_CLEANER

def clean_name(
    name: str, 
    province: str = None, 
    city: str = None, 
    district: str = None, 
    auto_remove_geo: bool = False
) -> str:
    """
    [单数接口] 清洗单个公司名
    用法: res = clean_name("四川长虹电器股份有限公司", "四川省")
    """
    cleaner = get_cleaner_instance()
    return cleaner.clean_logic(name, province, city, district, auto_remove_geo)

def clean_names(
    df: pd.DataFrame, 
    name_col: str, 
    prov_col: str = None, 
    city_col: str = None, 
    dist_col: str = None, 
    new_col_name: str = 'std_name',
    auto_remove_geo: bool = False
) -> pd.DataFrame:
    """
    [复数接口] Pandas 批量清洗
    用法: df = clean_names(df, 'firm_name', 'province', 'city')
    
    参数:
    ----------
    df : pd.DataFrame
        数据表
    name_col : str
        公司名列
    prov_col, city_col, dist_col : str, optional
        省市区列名 (可选)
    new_col_name : str
        新列名 (默认 'std_name')
    auto_remove_geo : bool
        是否自动利用地名库去除开头的地名 (需先生成 geo_data.pkl)
    """
    cleaner = get_cleaner_instance()
    
    def _apply_func(row):
        p = row[prov_col] if prov_col and prov_col in row else None
        c = row[city_col] if city_col and city_col in row else None
        d = row[dist_col] if dist_col and dist_col in row else None
        return cleaner.clean_logic(row[name_col], p, c, d, auto_remove_geo)

    df[new_col_name] = df.apply(_apply_func, axis=1)
    return df

# ==========================================
#  内置测试
# ==========================================
if __name__ == '__main__':
    # 模拟数据
    df = pd.DataFrame({
        'firm_name': ['四川长虹电器股份有限公司', '成都红旗连锁股份有限公司'],
        'prov': ['四川省', '']
    })
    
    print("--- 原始数据 ---")
    print(df)
    
    print("\n--- 清洗结果 (auto_remove_geo=True) ---")
    # 如果没运行 build_cache.py，这里会提示警告
    df = clean_names(df, 'firm_name', 'prov', new_col_name='clean', auto_remove_geo=True)
    
    print(df[['firm_name', 'clean']])