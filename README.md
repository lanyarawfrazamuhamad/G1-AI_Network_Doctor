AI Network Doctor 🩺🌐

AI-Powered Network Diagnosis and Analysis System

AI Network Doctor is an intelligent network diagnosis and analysis application developed using Python. The project combines Artificial Intelligence, Machine Learning, and network diagnostic tools to help users understand network conditions, identify potential problems, and analyze network performance.

🚀 Project Overview

The main goal of this project is to develop an intelligent assistant that can analyze network-related information, perform network diagnostics, and provide useful explanations and recommendations.

The application is designed with a graphical user interface (GUI) to make network analysis easier and more accessible.

✨ Main Features

- AI Assistant: A local AI chatbot powered by Ollama and Qwen2.5-Coder:3B.
- Network Diagnostics: Tools for checking IP addresses, URLs, connectivity, and network response.
- Machine Learning: Network traffic analysis using machine learning algorithms, including Random Forest.
- Dataset Management: Support for loading and processing network traffic datasets.
- Data Analysis: Network information processing and visualization.
- Graphical User Interface: A desktop application developed with PySide6.
- Local AI Processing: The AI assistant runs locally through Ollama without requiring an external AI API.

🛠️ Technologies Used

Technology| Purpose
Python| Main programming language
PySide6| Graphical User Interface
Ollama| Local AI model execution
Qwen2.5-Coder:3B| AI Assistant
Scikit-learn| Machine Learning
Random Forest| Network traffic classification
Pandas| Data processing
Matplotlib| Data visualization
Git & GitHub| Version control and project sharing

💻 Installation

1. Clone the repository

git clone https://github.com/lanyarawfrazamuhamad/G1-AI_Network_Doctor.git
cd G1-AI_Network_Doctor

2. Create a virtual environment

python -m venv .venv

3. Activate the environment

Windows PowerShell:

.venv\Scripts\Activate.ps1

4. Install dependencies

pip install -r requirements.txt

5. Install Ollama

Download Ollama from:

https://ollama.com/

6. Download the AI model

ollama pull qwen2.5-coder:3b

Make sure Ollama is running before using the AI Assistant.

▶️ How to Run

Run the main application:

python app.py

📊 Machine Learning Dataset

The project supports network traffic datasets for machine learning analysis.

The original development dataset includes CIC-IDS2017 traffic data.

Note: Large dataset files are not included in this GitHub repository. They must be obtained separately and placed in the appropriate dataset directory before running dataset-dependent training operations.

⚙️ System Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- Ollama installed
- Internet connection for downloading dependencies and the AI model
- Sufficient RAM and storage for local AI and machine learning operations

🎯 Project Objectives

1. Apply Artificial Intelligence to network diagnosis.
2. Identify and analyze potential network problems.
3. Use Machine Learning for network traffic analysis.
4. Provide an accessible graphical interface.
5. Explore local AI integration without relying on external AI APIs.

👩‍💻 Developer

Developed as an academic project in Communication Engineering.

Sulaimani Polytechnic University
College of Engineering
Communication Engineering

📌 Important Note

AI Network Doctor is an academic and educational project. Its diagnostic results and AI-generated recommendations should be considered supportive information and verified when used for real network troubleshooting.

---

AI Network Doctor — Making Network Diagnosis Smarter. 🌐🩺
