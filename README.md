# company_cleaner

**中国公司名称标准化清洗工具**，适用于经济学、公共管理等实证研究中对企业数据的预处理。

---

## 功能简介

在使用工商登记数据、上市公司数据等进行实证分析时，公司全称往往包含大量冗余信息（如"股份有限公司"、地名前缀等），导致数据合并（merge）失败率很高。本工具可以自动完成以下清洗工作：

| 清洗内容 | 示例 |
|---|---|
| 去除法律形式后缀 | 股份有限公司、有限责任公司、集团… |
| 去除括号及括号内容 | （集团）、(股份)… |
| 精准去除省市区前缀 | 四川省、成都市、武侯区… |
| 自动识别并去除地名开头（可选）| 依赖内置地名库 |

**清洗效果示例：**

```
四川长虹电器股份有限公司  →  长虹电器
成都红旗连锁股份有限公司  →  红旗连锁
贵州茅台酒股份有限公司    →  茅台酒
```

---

## 安装

```bash
pip install -e .
```

> 在项目根目录（含 `setup.py` 的目录）下运行以上命令，以"开发模式"安装，修改源码后无需重新安装。

---

## 快速上手

### 1. 清洗单个公司名

```python
from company_cleaner import clean_name

result = clean_name("四川长虹电器股份有限公司", province="四川省")
print(result)  # 输出：长虹电器
```

### 2. 批量清洗 DataFrame（推荐）

```python
import pandas as pd
from company_cleaner import clean_names

df = pd.DataFrame({
    'firm_name': ['四川长虹电器股份有限公司', '成都红旗连锁股份有限公司', '贵州茅台酒股份有限公司'],
    'province':  ['四川省',                 '四川省',                 '贵州省'],
    'city':      ['绵阳市',                 '成都市',                 '遵义市'],
})

df = clean_names(df, name_col='firm_name', prov_col='province', city_col='city')
print(df[['firm_name', 'std_name']])
```

输出：

```
              firm_name  std_name
0  四川长虹电器股份有限公司      长虹电器
1  成都红旗连锁股份有限公司      红旗连锁
2    贵州茅台酒股份有限公司       茅台酒
```

### 3. 启用自动地名识别（进阶）

当数据中没有单独的省市列时，可以启用 `auto_remove_geo=True`，利用内置地名库自动识别并去除公司名开头的地名。

**第一步：生成地名缓存（只需运行一次）**

```bash
cd raw_date
python build_cache.py
```

**第二步：使用 `auto_remove_geo` 参数**

```python
result = clean_name("成都红旗连锁股份有限公司", auto_remove_geo=True)
print(result)  # 输出：红旗连锁
```

---

## 接口说明

### `clean_name`（单条清洗）

```python
clean_name(name, province=None, city=None, district=None, auto_remove_geo=False)
```

| 参数 | 类型 | 说明 |
|---|---|---|
| `name` | str | 公司全称 |
| `province` | str | 省份名（可选），如"四川省" |
| `city` | str | 城市名（可选），如"成都市" |
| `district` | str | 区县名（可选），如"武侯区" |
| `auto_remove_geo` | bool | 是否启用自动地名识别，默认 False |

### `clean_names`（批量清洗）

```python
clean_names(df, name_col, prov_col=None, city_col=None, dist_col=None,
            new_col_name='std_name', auto_remove_geo=False)
```

| 参数 | 类型 | 说明 |
|---|---|---|
| `df` | DataFrame | 输入数据表 |
| `name_col` | str | 公司名所在列名 |
| `prov_col` | str | 省份列名（可选） |
| `city_col` | str | 城市列名（可选） |
| `dist_col` | str | 区县列名（可选） |
| `new_col_name` | str | 输出新列列名，默认 `std_name` |
| `auto_remove_geo` | bool | 是否启用自动地名识别，默认 False |

---

## 项目结构

```
company_cleaner/
├── company_cleaner/
│   ├── __init__.py        # 对外暴露 clean_name、clean_names
│   ├── cleaner.py         # 核心清洗逻辑
│   └── geo_data.pkl       # 地名库缓存（由 build_cache.py 生成）
├── raw_date/
│   ├── 2022.csv           # 原始行政区划数据
│   └── build_cache.py     # 生成地名库缓存的脚本
├── setup.py
└── README.md
```

---

## 依赖

- Python 3.7+
- pandas

---

## 常见问题

**Q：为什么推荐用 `prov_col` / `city_col` 传入省市，而不是直接用 `auto_remove_geo`？**

A：精准传入省市列效果更稳定，不依赖地名库，且速度更快。`auto_remove_geo` 适用于数据中没有单独地区列的情况。

**Q：运行时提示"未找到地名库"怎么办？**

A：进入 `raw_date/` 目录，运行 `python build_cache.py` 生成 `geo_data.pkl` 文件即可。

---

## License

MIT
