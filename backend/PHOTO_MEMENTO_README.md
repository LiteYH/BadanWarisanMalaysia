# Photo Memento Feature - Malaysian Heritage Style Enhancement

## Overview

The Photo Memento feature allows visitors to heritage sites to create AI-enhanced souvenir photos that incorporate traditional Malaysian heritage style elements. The system preserves the original building and visitor faces while adding cultural decorative elements.

## Available Heritage Styles

### 1. Chinese Heritage (Peranakan)
- **Colors**: Red, gold, turquoise accents
- **Patterns**: Peranakan tiles, floral motifs, Chinese lanterns
- **Mood**: Warm, festive, elegant
- **Description**: Enhances photos with traditional Malaysian-Chinese heritage elements including Peranakan patterns, intricate Chinese lantern motifs, and delicate floral designs.

### 2. Malay Heritage (Batik & Songket)
- **Colors**: Gold, brown, blue, green (earthy & vibrant)
- **Patterns**: Batik, songket, floral, geometric
- **Mood**: Warm, cultural, elegant
- **Description**: Applies subtle batik patterns, songket textures, wooden carvings, and decorative Malay motifs in earthy and vibrant tones.

### 3. Indian Heritage (Temple & Textile)
- **Colors**: Bright red, orange, gold, turquoise, deep blue
- **Patterns**: Mandala, paisley, textile motifs
- **Mood**: Vibrant, festive, elegant
- **Description**: Integrates ornate Indian textile patterns, vibrant sari-inspired colors, intricate floral and mandala motifs, and temple architectural accents.

## API Endpoints

### Get All Available Styles
```http
GET /api/photo/styles
```
Returns a list of all available heritage styles with their descriptions.

**Response:**
```json
[
  {
    "style": "chinese",
    "name": "Chinese Heritage (Peranakan)",
    "description": "Traditional Malaysian-Chinese heritage with Peranakan elements",
    "colors": ["red", "gold", "turquoise"],
    "patterns": ["Peranakan tiles", "floral motifs", "Chinese lanterns"],
    "mood": "warm, festive, elegant"
  },
  ...
]
```

### Get Specific Style Information
```http
GET /api/photo/styles/{style}
```
Get detailed information about a specific heritage style.

**Parameters:**
- `style`: One of `chinese`, `malay`, or `indian`

### Enhance Photo
```http
POST /api/photo/enhance
```
Enhance a photo with Malaysian heritage style elements.

**Form Data:**
- `photo`: Image file (JPEG or PNG)
- `style`: Heritage style (`chinese`, `malay`, or `indian`)

**Response:**
```json
{
  "success": true,
  "message": "Photo enhanced with Chinese Heritage (Peranakan) style",
  "style": "chinese",
  "output_filename": "enhanced_chinese_a1b2c3d4.jpg"
}
```

### Download Enhanced Photo
```http
GET /api/photo/download/{filename}
```
Download the enhanced photo.

**Parameters:**
- `filename`: The filename returned from the enhance endpoint

### Cleanup Photo
```http
DELETE /api/photo/cleanup/{filename}
```
Delete a temporary enhanced photo from the server.

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the `backend` directory:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

Get your Gemini API key from: https://makersuite.google.com/app/apikey

### 3. Run the Backend
```bash
cd backend
python -m uvicorn app.main:app --reload
```

The API will be available at: http://localhost:8000

## User Flow

1. **Visit Heritage Site**: User visits a Malaysian heritage site
2. **Take Photo**: User takes a photo at the heritage building
3. **Select Style**: User selects one of three heritage styles (Chinese, Malay, or Indian)
4. **Upload & Enhance**: User uploads their photo and the system enhances it with the selected style
5. **Download Memento**: User receives and downloads their enhanced photo as a souvenir

## Technical Details

### Technologies Used
- **Google Gemini API**: AI-powered image enhancement
- **FastAPI**: Backend API framework
- **Pillow (PIL)**: Image processing
- **Pydantic**: Data validation

### Image Requirements
- **Formats**: JPEG, PNG
- **Content**: Should include both the heritage building and visitors
- **Quality**: Higher resolution photos produce better results

### Key Features
- ✅ Preserves heritage building architecture
- ✅ Maintains visitor faces and expressions
- ✅ Does not add or remove people
- ✅ Adds culturally appropriate decorative elements
- ✅ Maintains realistic lighting and shadows
- ✅ Creates high-quality souvenir photos

## API Testing with Swagger UI

Once the backend is running, visit: http://localhost:8000/docs

You can test all endpoints interactively using the built-in Swagger UI.

## Example Usage (Python)

```python
import requests

# Get available styles
response = requests.get("http://localhost:8000/api/photo/styles")
styles = response.json()
print(styles)

# Enhance a photo
with open("my_photo.jpg", "rb") as f:
    files = {"photo": f}
    data = {"style": "malay"}
    response = requests.post(
        "http://localhost:8000/api/photo/enhance",
        files=files,
        data=data
    )
    result = response.json()
    print(result)

# Download enhanced photo
filename = result["output_filename"]
response = requests.get(f"http://localhost:8000/api/photo/download/{filename}")
with open(f"enhanced_{filename}", "wb") as f:
    f.write(response.content)
```

## Example Usage (cURL)

```bash
# Get available styles
curl http://localhost:8000/api/photo/styles

# Enhance a photo
curl -X POST "http://localhost:8000/api/photo/enhance" \
  -F "photo=@my_photo.jpg" \
  -F "style=chinese"

# Download enhanced photo
curl -O "http://localhost:8000/api/photo/download/enhanced_chinese_a1b2c3d4.jpg"
```

## Important Notes

⚠️ **Note on Image Generation**: The current implementation uses Gemini 2.0 Flash, which is primarily designed for image understanding and analysis. For production-level image generation and enhancement, consider integrating with:
- Google Imagen API
- Stable Diffusion
- Other image generation services

The current implementation provides the complete infrastructure and can be easily adapted when image generation APIs are available.

## Troubleshooting

### "GEMINI_API_KEY not set" Error
Make sure you have created a `.env` file with your Gemini API key.

### "Invalid file type" Error
Only JPEG and PNG images are supported. Convert your image to one of these formats.

### Module Import Errors
Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Future Enhancements

- [ ] Integration with Imagen API for actual image generation
- [ ] Batch processing support
- [ ] Advanced style customization options
- [ ] Image quality optimization
- [ ] Caching for frequently used styles
- [ ] User feedback and rating system
