# Quick Setup Guide

## 🚀 Get Started in 5 Minutes

### Option 1: Automatic Setup (Recommended)

1. **Run the setup script:**
   ```bash
   python setup.py
   ```

2. **Start both servers:**
   - **Windows:** Double-click `run_servers.bat`
   - **Mac/Linux:** Run `./run_servers.sh`

3. **Open your browser:** Go to `http://localhost:3000`

### Option 2: Manual Setup

#### Backend (Django)
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start Django server
python manage.py runserver
```

#### Frontend (Next.js)
```bash
# Navigate to frontend directory
cd Frontend

# Install dependencies
npm install

# Start Next.js server
npm run dev
```

## 🔧 Configuration

The project is pre-configured for development. Key settings:

- **Django API:** `http://localhost:8000`
- **Next.js Frontend:** `http://localhost:3000`
- **CORS:** Enabled for cross-origin requests
- **File Uploads:** Stored in `media/` directory

## 📁 Project Structure

```
KRISHNA PROJECT/
├── core/                    # Django app with API endpoints
├── Frontend/               # Next.js frontend
├── media/                  # Uploaded images
├── requirements.txt        # Python dependencies
├── setup.py               # Automatic setup script
├── run_servers.bat        # Windows server launcher
└── run_servers.sh         # Unix server launcher
```

## 🎯 Usage

1. **Encrypt a message:**
   - Upload an image
   - Enter your secret message
   - Provide encryption keyword
   - Download the steganographic image

2. **Decrypt a message:**
   - Upload the steganographic image
   - Enter the decryption keyword
   - View the hidden message

## 🐛 Troubleshooting

### Common Issues

1. **"Module not found" errors:**
   - Run `pip install -r requirements.txt`

2. **CORS errors:**
   - Ensure Django server is running on port 8000
   - Check that CORS headers are properly configured

3. **File upload issues:**
   - Verify `media/` directory exists and is writable

4. **Port already in use:**
   - Kill existing processes on ports 8000 and 3000
   - Or change ports in settings

### Getting Help

- Check the full `README.md` for detailed documentation
- Ensure both servers are running simultaneously
- Check browser console for frontend errors
- Check Django logs for backend errors

## 🔒 Security Notes

- This is a development setup with debug mode enabled
- For production, update Django settings accordingly
- File uploads are stored locally in the `media/` directory
- All activities are logged for forensic purposes
