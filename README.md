# Steganography Suite - Django + Next.js

A full-stack steganography application that allows users to hide secret messages within images using advanced encryption and steganography techniques.

## Features

- **Encrypt & Hide**: Conceal secret messages within innocent-looking images
- **Reveal & Decrypt**: Extract hidden messages from steganographic images
- **Forensic Logging**: Track all encryption/decryption activities
- **Modern UI**: Beautiful, responsive frontend built with Next.js and Tailwind CSS
- **RESTful API**: Django backend with REST API endpoints
- **Secure**: AES encryption for message security

## Project Structure

```
KRISHNA PROJECT/
├── core/                          # Django app
│   ├── crypto_module/            # AES encryption module
│   ├── stego_module/             # Steganography module
│   ├── forensic_module/          # Logging module
│   ├── templates/                # Django templates
│   ├── views.py                  # Django views (template + API)
│   ├── urls.py                   # URL routing
│   ├── forms.py                  # Django forms
│   └── models.py                 # Django models
├── forensics_cryptic/            # Django project settings
│   ├── settings.py               # Django settings
│   ├── urls.py                   # Main URL configuration
│   └── wsgi.py                   # WSGI configuration
├── Frontend/                     # Next.js frontend
│   ├── app/                      # Next.js app directory
│   ├── components/               # React components
│   ├── package.json              # Frontend dependencies
│   └── next.config.mjs           # Next.js configuration
├── media/                        # Uploaded and processed images
├── static/                       # Static files
├── manage.py                     # Django management script
└── requirements.txt              # Python dependencies
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 18+
- npm or pnpm

### Backend Setup (Django)

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Django migrations:**
   ```bash
   python manage.py migrate
   ```

3. **Start Django development server:**
   ```bash
   python manage.py runserver
   ```

   The Django backend will be available at `http://localhost:8000`

### Frontend Setup (Next.js)

1. **Navigate to the Frontend directory:**
   ```bash
   cd Frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   # or
   pnpm install
   ```

3. **Start Next.js development server:**
   ```bash
   npm run dev
   # or
   pnpm dev
   ```

   The frontend will be available at `http://localhost:3000`

## API Endpoints

### Encryption
- **POST** `/api/encrypt/`
  - **Body**: `FormData` with `message`, `keyword`, and `image`
  - **Response**: JSON with success status and download URL

### Decryption
- **POST** `/api/decrypt/`
  - **Body**: `FormData` with `keyword` and `image`
  - **Response**: JSON with success status and decrypted message

### Logs
- **GET** `/api/logs/`
  - **Response**: JSON with forensic logs

## Usage

1. **Open the application** in your browser at `http://localhost:3000`

2. **To encrypt a message:**
   - Click "Start Encrypting"
   - Enter your secret message
   - Upload a cover image
   - Enter an encryption keyword
   - Click "Encrypt & Hide"
   - Download the steganographic image

3. **To decrypt a message:**
   - Click "Start Decrypting"
   - Upload the steganographic image
   - Enter the decryption keyword
   - Click "Reveal Message"
   - View the hidden message

## Development

### Running Both Servers

You can run both servers simultaneously:

**Terminal 1 (Django):**
```bash
python manage.py runserver
```

**Terminal 2 (Next.js):**
```bash
cd Frontend
npm run dev
```

### Environment Variables

Create a `.env.local` file in the Frontend directory:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Technologies Used

### Backend
- **Django 5.2.4**: Web framework
- **Django REST Framework**: API development
- **Django CORS Headers**: Cross-origin resource sharing
- **Pillow**: Image processing
- **Cryptography**: AES encryption
- **Pandas**: Data processing

### Frontend
- **Next.js 15**: React framework
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling
- **Radix UI**: Component library
- **Lucide React**: Icons

## Security Features

- AES encryption for message security
- Secure file upload handling
- CORS configuration for API access
- Forensic logging of all activities

## Troubleshooting

### Common Issues

1. **CORS Errors**: Ensure Django server is running and CORS is properly configured
2. **File Upload Issues**: Check media directory permissions
3. **API Connection Errors**: Verify both servers are running and ports are correct

### Debug Mode

Both Django and Next.js are configured for development with debug mode enabled. For production, update the settings accordingly.

## License

This project is for educational and research purposes.
