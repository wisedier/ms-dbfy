# MS-DBFY

Simple Flask application for document management.

## Setup Instructions

### 1. Create Python Virtual Environment

```bash
python -m venv .venv
```

### 2. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Flask Application

```bash
python app.py
```

### Accessing the Application from Another Host

Since the Flask app is running with `host="0.0.0.0"` and `port=5000`, it is accessible to other devices on the same network.

To use the application from another computer/device:

1. **Find the local IP address** of the computer running the app (e.g., `192.168.1.100`).

2. **Open a browser** on another device and go to:

```
http://<your_computer_ip>:5000
```

For example:
```
http://192.168.1.100:5000
```

> **Note**: Make sure any firewalls allow incoming connections on port 5000, or adjust your firewall rules accordingly.
