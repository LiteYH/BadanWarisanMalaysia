# Photo Memento - Quick Start Guide

## Prerequisites
- ✅ Python 3.11+ installed
- ✅ Node.js and npm installed
- ✅ Backend dependencies installed (`pip install -r backend/requirements.txt`)
- ✅ Google Gemini API key (get from: https://makersuite.google.com/app/apikey)

## Step 1: Set Up Environment Variables

Create `backend/.env` file:
```bash
GEMINI_API_KEY=your_actual_api_key_here
```

## Step 2: Start the Backend

```bash
cd backend
python -m uvicorn app.main:app --reload
```

Backend will run on: http://localhost:8000

## Step 3: Start the Frontend

In a new terminal:
```bash
cd frontend
npm run dev
```

Frontend will run on: http://localhost:5173

## Step 4: Test the Feature

1. Open http://localhost:5173 in your browser
2. Click on **"Photo Memento"**
3. Upload a photo (JPEG or PNG, max 10MB)
4. Select a heritage style:
   - **Chinese Heritage** - Peranakan elements
   - **Malay Heritage** - Batik and songket  
   - **Indian Heritage** - Temple and textile patterns
5. Click **"Continue to Processing"**
6. Wait for the enhancement to complete
7. View and download your enhanced photo!

## Test the API Directly

### Using the test script:
```bash
cd backend
python test_photo_api.py path/to/your/photo.jpg
```

### Using Swagger UI:
Visit: http://localhost:8000/docs

### Using cURL:
```bash
# Get available styles
curl http://localhost:8000/api/photo/styles

# Enhance a photo
curl -X POST "http://localhost:8000/api/photo/enhance" \
  -F "photo=@your_photo.jpg" \
  -F "style=malay"
```

## Troubleshooting

### Error: "GEMINI_API_KEY not set"
- Make sure you created `backend/.env` file
- Verify the API key is correct
- Restart the backend server

### Error: "Cannot connect to backend"
- Ensure backend is running on port 8000
- Check if another service is using port 8000
- Try: `python -m uvicorn app.main:app --reload --port 8001`

### Error: "Invalid file type"
- Only JPEG and PNG files are supported
- Check file extension (.jpg, .jpeg, .png)

### Frontend not connecting to backend
- Verify backend is running
- Check browser console for CORS errors
- Backend allows origins: localhost:5173, localhost:3000

## Heritage Styles Guide

### 🏮 Chinese Heritage
**Best for**: Heritage sites with Chinese architectural elements, temples, kongsi buildings
**Colors**: Red, gold, turquoise
**Elements**: Peranakan tiles, Chinese lanterns, floral patterns

### 🌺 Malay Heritage
**Best for**: Traditional Malay houses, kampung settings, wooden structures
**Colors**: Gold, brown, blue, green (earthy tones)
**Elements**: Batik patterns, songket textures, geometric designs

### 🕉️ Indian Heritage
**Best for**: Hindu temples, colorful cultural sites, Little India areas
**Colors**: Bright red, orange, gold, turquoise, deep blue
**Elements**: Mandala patterns, paisley, temple architectural accents

## API Endpoints Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/photo/styles` | Get all available heritage styles |
| GET | `/api/photo/styles/{style}` | Get specific style info |
| POST | `/api/photo/enhance` | Enhance photo with selected style |
| GET | `/api/photo/download/{filename}` | Download enhanced photo |
| DELETE | `/api/photo/cleanup/{filename}` | Delete temporary photo |

## Tips for Best Results

1. **Photo Quality**: Use high-resolution photos for better results
2. **Heritage Building**: Include the heritage building prominently
3. **Lighting**: Well-lit photos work best
4. **People**: Visitors' faces should be clearly visible
5. **Style Selection**: Choose the style that matches the heritage site

## Need Help?

- 📚 Full documentation: `backend/PHOTO_MEMENTO_README.md`
- 🔧 Implementation details: `PHOTO_MEMENTO_IMPLEMENTATION.md`
- 🐛 Check backend logs for detailed error messages
- 💻 Use Swagger UI for API testing: http://localhost:8000/docs
