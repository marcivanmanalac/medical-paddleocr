# Medical OCR Application

A full-stack, local-first application to securely upload medical document images and extract text using AI (PaddleOCR) without an internet connection.

It provides role-based access control (Admin, Doctor/Nurse, Patient) allowing medical staff to manage and upload documents, and patients to view their own records across the local network.

## Architecture

- **Frontend**: Vue 3, Vite, Tailwind CSS v4, Pinia
- **Backend**: Python HTTP API using FastAPI, managed by `uv`
- **Database**: Local MongoDB database (using `motor` for async Python interaction)
- **AI/OCR Engine**: `paddleocr` Python library for local image-to-text extraction

## Prerequisites

Before running the application, make sure you have the following installed on your system:

1. **Node.js & npm** (for the Vue frontend)
2. **Python 3.10+**
3. **uv** (an extremely fast Python package and project manager)
4. **MongoDB Native** (a local instance running on the default port `27017`)

---

## 🚀 Installation & Setup

### 1. Start the Database

The application requires MongoDB to be running in the background. If installed via your package manager, start the service:

```bash
sudo systemctl start mongod
```

_(By default, the app looks for MongoDB at `mongodb://localhost:27017`)_

### 2. Setup the Backend

The backend utilizes FastAPI and PaddleOCR. Dependencies are managed tightly using `uv`.

```bash
# Navigate to the backend directory
cd backend/

# Install dependencies using uv into a virtual environment
uv sync

# (Optional) Verify OCR engine dependencies
# uv run python test_ocr.py
```

_Note: The first time you run PaddleOCR, it will automatically download its pre-trained inference models to your home directory (`~/.paddlex`)._

### 3. Setup the Frontend

The frontend uses Vite and Tailwind v4.

```bash
# Navigate to the frontend directory
cd frontend/

# Install Node dependencies
npm install
```

---

## 🛠️ Running the Application

### 🚀 Production Mode (Recommended)

The easiest way to run the entire stack (Database, Backend, Frontend) is with Docker Compose. This automatically installs the system-level C++ dependencies for OpenCV and PaddleOCR without cluttering your host system.

```bash
# Start the full stack in detached mode
docker compose up -d
```

- The application will be accessible at `http://localhost` (or your local IP: `http://192.168.x.x`).
- The backend API runs internally and maps to port `8000`.
- MongoDB mounts its data to a persistent Docker volume.
- The PaddleOCR model is saved in a volume (`paddlex_data`) so it isn't repeatedly downloaded.

To stop the application:

```bash
docker compose down
```

### 🛠️ Development Mode

If you are a developer and wish to run the parts locally for debugging:

**1. Start the Backend Server**

```bash
cd backend/
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

_The backend API will run at `http://your-local-ip:8000`._

**2. Start the Frontend Server**

```bash
cd frontend/
npm run dev
```

_The Vite terminal output will display the `Network:` IP address you can use to load the web app on your phone or other local devices._

---

## 👥 Usage & Test Accounts

On startup, the application database is automatically seeded with test accounts if they don't exist. Alternatively, you can use the interactive **"Register here"** button on the Login page to create brand new accounts!

**Available Default Accounts:**

- **Doctor:** `TestDoctor` / `TestPassword123`
- **Patient:** `TestPatient` / `TestPassword123`
- **Admin:** `TestAdmin` / `TestPassword123`

### The Upload Flow

1. Log into a mobile device on your local network as `TestDoctor`.
2. Enter a patient's username (e.g. `TestPatient`).
3. Tap "Choose File". Your mobile device will automatically prompt you to open the **Camera**.
4. Take a picture of the document and click Upload.
5. Watch the dashboard; the extracted text and the original image will appear side-by-side once the local PaddleOCR processing finishes!
6. Log out and switch to the `TestPatient` account to see that the portal strictly shows only documents assigned to that patient.
