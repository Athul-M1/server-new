# AI Fake News Detection Server

An AI-powered backend server that detects whether a news article is **Real or Fake** using Machine Learning.
Built with **Flask**, **Python**, and **Natural Language Processing (NLP)** techniques.

## 🚀 Features

* Fake news detection using a trained machine learning model
* REST API for checking news authenticity
* Text preprocessing and vectorization
* Fast predictions using a trained `vectorizer.pkl`
* Easy integration with frontend applications

## 🛠️ Tech Stack

* Python
* Flask
* Scikit-learn
* Pandas
* NumPy
* Pickle (for loading trained models)

## 📂 Project Structure

```
ai-fake-news-server/
│
├── models_data/
│   ├── model.pkl
│   └── vectorizer.pkl
│
├── run.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```
git clone https://github.com/Athul-M1/ai-fake-news-server.git
cd ai-fake-news-server
```

### 2. Create a virtual environment

```
python -m venv venv
```

### 3. Activate the virtual environment

Windows

```
venv\Scripts\activate
```

Mac / Linux

```
source venv/bin/activate
```

### 4. Install dependencies

```
pip install -r requirements.txt
```

## ▶️ Running the Server

```
python run.py
```

The server will start locally.


## 🧠 How It Works

1. News text is received via API request.
2. Text is transformed using a trained **TF-IDF vectorizer**.
3. The trained ML model predicts whether the news is **Fake or Real**.
4. The prediction result is returned as a JSON response.

## 📌 Future Improvements

* Add frontend interface
* Improve model accuracy
* Add phishing website detection module
* Deploy API online

## 👨‍💻 Author

**Athul M**
Full Stack Developer at Weblio Solutions

GitHub: https://github.com/Athul-M1
