from setuptools import setup, find_packages

setup(
    name="company_cleaner",
    version="0.2",          # 建议升级一个小版本号
    packages=find_packages(),
    package_data={
        # 允许包内包含 csv 和 pkl 文件
        "company_cleaner": ["*.csv", "*.pkl"],
    },
    include_package_data=True,
    install_requires=["pandas"],
    description="中国公司名称清洗工具 (含自动去地名功能)",
)