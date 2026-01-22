# 🚀 Enterprise AI Copilot

**An enterprise-grade AI knowledge copilot that allows teams to upload documents, chat with their knowledge base, manage admin actions securely, and monitor system metrics — all powered by FastAPI, Docker, and modern LLM tooling.**

---

## ✨ Features

### 📄 Document Upload & Ingestion
* **Upload:** Support for PDFs and text files.
* **Processing:** Automatic chunking and vector indexing for efficient retrieval.

### 💬 AI Chat Interface
* **Interactive:** Ask questions directly against your uploaded knowledge base.
* **Smart:** Provides context-aware responses based on your data.

### 🔐 Admin Authentication
* **Secure:** JWT-based login system.
* **Control:** Admin-only actions to reset the Knowledge Base, view stats, and generate reports.

### 📊 Admin Dashboard
* **Visuals:** Built with Streamlit for easy monitoring.
* **Metrics:** Track index size, evaluation metrics, and chat history.

### 🐳 Dockerized Architecture
* **Backend:** FastAPI (Python)
* **Frontend:** Nginx (Static UI)
* **Dashboard:** Streamlit
* **Orchestration:** Docker Compose for one-click deployment.

### 🛠 Production-Ready Config
* **Reliable:** Includes environment variables, health checks, and auto-repair index options.

---

## 🧱 Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | FastAPI (Python) |
| **Frontend** | HTML / CSS / JS (served via Nginx) |
| **Auth** | JWT (JSON Web Tokens) |
| **Dashboard** | Streamlit |
| **Vector Store** | FAISS |
| **Embeddings** | Sentence Transformers |
| **Containerization** | Docker & Docker Compose |

---

## 📂 Project Structure

```bash
enterprise-copilot/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── data/
│   │   └── main.py
│   └── Dockerfile
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── styles.css
│
├── streamlit/
│   └── streamlit_dashboard.py
│
├── eval/
├── docker-compose.yml
├── .env.example
├── requirements.txt
└── README.md
```
---

### ⚙️ Environment SetupCreate a .env file in the root directory and add the following configuration:Ini, TOML# App
* APP_NAME=Enterprise Knowledge Copilot
* DEV_MODE=true
* AUTO_REPAIR_INDEX=true

# Admin
* ADMIN_USER=admin
* ADMIN_PASS=StrongPass123

# JWT
JWT_SECRET_KEY=SuperSecretChangeMe
JWT_ALG=HS256
JWT_EXPIRE_MIN=1440

# LLM (optional)
OLLAMA_BASE=[http://host.docker.internal:11434](http://host.docker.internal:11434)
OLLAMA_MODEL=phi3

---

## ▶️ Run the Application (Docker)

Run the following command in your terminal to build and start all services:

```bash
docker compose up --build
```

### 🔐 Admin Login

* **Username:** `ADMIN_USER` (value defined in your `.env`)
* **Password:** `ADMIN_PASS` (value defined in your `.env`)

> **Note:** Admin login enables sensitive actions such as resetting the knowledge base, viewing system stats, and downloading evaluation reports.

---

### 🧪 Health Check

To verify the API is running correctly, use this command:

```bash
curl [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

```
### 🔗 Access URLs

| Service | URL |
| :--- | :--- |
| **Frontend UI** | [http://127.0.0.1:5601](http://127.0.0.1:5601) |
| **Backend API** | [http://127.0.0.1:8000](http://127.0.0.1:8000) |
| **API Docs** | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) |
| **Dashboard** | [http://127.0.0.1:8502](http://127.0.0.1:8502) |

---

### 📊 Admin Capabilities
* Reset Knowledge Base: Instantly clear the current vector index. 
* Monitor Index: View current index size, document count, and metadata.
* Evaluation: Access, download, and view detailed evaluation history and system reports.
---

### 🧠 Use Cases
* Internal Knowledge Base: Centralize all company documentation for easy employee access.
* Policy & Document Q&A: Provide instant answers for HR policies, technical manuals, or legal docs.
* Secure RAG: A completely private Retrieval Augmented Generation system for sensitive enterprise data.
---

### 🔒 Security Notes
* Change Credentials: Always update the default admin credentials in .env before production use.

* Rotate Keys: Periodically update the JWT_SECRET_KEY to maintain security.

* Git Safety: Ensure your .env file is added to your .gitignore to prevent accidental leaks.

* Data Privacy: The backend/app/data directory is excluded from Git tracking to protect your private vector index.

 
 ---

### 🛣 Roadmap
[x] JWT Auth: Secure token-based authentication.

[x] Admin Panel: Streamlit-powered management dashboard.

[ ] Role-Based Access Control (RBAC): Granular permissions for different user levels.

[ ] Multi-tenant Support: Separate environments for different teams/clients.

[ ] CI/CD Pipeline: Automated testing and deployment.

[ ] Cloud Deployment: Documentation for AWS, GCP, and Azure.

### 👤 Author
#### Avdhut Shinde AI / ML Engineer GitHub: https://github.com/Avdhut30

#### ⭐ Support
##### If you like this project, please give it a ⭐ on GitHub — it helps a lot!


