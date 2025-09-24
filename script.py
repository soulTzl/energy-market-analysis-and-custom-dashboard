# CFP Energy Trading Dashboard Project
# Create the main project structure and requirements

import os
import json

# Create project directory structure
project_structure = {
    "cfp_energy_dashboard/": {
        "data/": {
            "raw/": {},
            "processed/": {},
            "historical/": {}
        },
        "src/": {
            "data_collection/": {},
            "analysis/": {},
            "models/": {},
            "visualization/": {}
        },
        "notebooks/": {},
        "config/": {},
        "tests/": {},
        "outputs/": {
            "reports/": {},
            "charts/": {}
        }
    }
}

def create_directory_structure(structure, base_path=""):
    for key, value in structure.items():
        path = os.path.join(base_path, key)
        if isinstance(value, dict):
            os.makedirs(path, exist_ok=True)
            create_directory_structure(value, path)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)

# Create the directory structure
create_directory_structure(project_structure)

print("✅ Project directory structure created successfully!")

# Create requirements.txt
requirements = """
pandas>=2.0.0
numpy>=1.24.0
matplotlib>=3.7.0
seaborn>=0.12.0
plotly>=5.14.0
dash>=2.10.0
yfinance>=0.2.0
requests>=2.31.0
python-dotenv>=1.0.0
scikit-learn>=1.3.0
statsmodels>=0.14.0
beautifulsoup4>=4.12.0
lxml>=4.9.0
openpyxl>=3.1.0
xlsxwriter>=3.1.0
schedule>=1.2.0
streamlit>=1.24.0
ta-lib>=0.4.0
quantlib>=1.31
"""

with open("cfp_energy_dashboard/requirements.txt", "w") as f:
    f.write(requirements.strip())

print("✅ Requirements file created!")