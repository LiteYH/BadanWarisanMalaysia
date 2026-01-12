# AI Video Memento Feature

## 🎬 Overview

The AI Video Memento feature allows users to transform their photos into AI-generated videos celebrating Malaysian heritage and culture. This feature integrates Gemini AI for content generation and implements multi-layer content safety validation.

## ✨ Features

### 1. **Image Upload**
- Support for PNG, JPG images (max 10MB)
- Live preview of uploaded images
- Easy drag-and-drop interface

### 2. **Malaysian Cultural Prompt Suggestions**
- 12 pre-curated Malaysian cultural themes
- Floating animated bubbles UI
- Categories include:
  - Heritage Sites (Batu Caves, Melaka)
  - Nature & Flora (Rainforest, Hibiscus)
  - Festivals (Thaipusam)
  - Food Culture (Nasi Lemak, Rendang)
  - Iconic Landmarks (KLCC, Langkawi)
  - Traditional Arts (Wayang Kulit, Batik)
  - Cultural Dance (Joget)

### 3. **Custom Prompt Input**
- Text area for custom prompts (5-500 characters)
- Real-time character counter
- Live safety validation with visual feedback

### 4. **Content Safety System**

#### Multi-Layer Validation:
1. **Keyword Blacklist**: Filters banned words across categories
   - Violence & weapons
   - Discrimination & hate speech
   - Political controversy
   - Religious insensitivity
   - Explicit content
   - Dangerous activities

2. **AI-Powered Analysis**: Uses Gemini to detect nuanced safety issues

3. **Visual Safety Indicators**:
   - ✅ Green badge: Safe content
   - ⚠️ Red badge: Unsafe content detected
   - Real-time feedback as user types

### 5. **Video Customization**
- **Duration Selector**: Choose 10-20 second videos
- **Style Presets**:
  - 🎬 Cinematic: Dramatic lighting, film-like quality
  - ✨ Vibrant: Colorful, energetic atmosphere
  - 📽️ Nostalgic: Vintage, warm tones
  - 🏙️ Modern: Contemporary, sleek design

### 6. **Prompt Enhancement**
- Automatic quality modifiers added
- Safety guidelines appended
- Style-specific enhancements applied

## 🛠️ Technical Implementation

### Backend (FastAPI)

**Endpoints:**
- `GET /api/video-memento/suggestions` - Get Malaysian cultural prompts
- `POST /api/video-memento/validate-prompt` - Validate prompt safety
- `POST /api/video-memento/generate` - Generate AI video
- `GET /api/video-memento/health` - Service health check

**Key Files:**
- `backend/app/schemas/video_memento.py` - Pydantic models
- `backend/app/services/video_service.py` - Core business logic
- `backend/app/api/routes/video_memento.py` - API routes

### Frontend (React + TypeScript)

**Components:**
- `VideoMemento.tsx` - Main page component
- `FloatingSuggestions.tsx` - Animated suggestion bubbles

**Features:**
- Heritage-themed UI matching existing design
- Framer Motion animations
- Real-time safety validation
- Responsive design

## 🎨 Design Theme

The UI follows the existing heritage theme:
- **Colors**: Heritage gold, cream, navy, brown
- **Typography**: Playfair Display (headings), Inter (body)
- **Components**: Shadcn UI library
- **Animations**: Smooth transitions and hover effects

## 🔒 Content Safety Guidelines

**Allowed Content:**
- ✅ Malaysian cultural celebrations
- ✅ Heritage sites and landmarks
- ✅ Traditional arts and crafts
- ✅ Nature and wildlife
- ✅ Family-friendly activities
- ✅ Respectful cultural representations

**Prohibited Content:**
- ❌ Violence or weapons
- ❌ Discrimination or hate speech
- ❌ Political controversy
- ❌ Religious mockery or insensitivity
- ❌ Explicit or sexual content
- ❌ Dangerous activities or self-harm

## 🚀 Usage Flow

1. **Upload Image**: User selects a photo
2. **Choose/Enter Prompt**: 
   - Click floating bubble for suggestion, OR
   - Type custom prompt
3. **Safety Check**: Real-time validation (debounced 500ms)
4. **Customize**: Select duration and style
5. **Generate**: Click generate button
6. **Review Result**: View generated video

## 📊 API Response Example

```json
{
  "video_url": "/api/videos/generated_1234567890.mp4",
  "status": "completed",
  "message": "Video generated successfully!",
  "generation_time": 2.34,
  "prompt_used": "Transform into Batu Caves with morning sun rays, cinematic lighting, high quality, family-friendly"
}
```

## 🔧 Configuration

**Environment Variables (.env):**
```env
GEMINI_API_KEY=your_api_key_here
```

**Rate Limiting (Planned):**
- 3 videos per user per hour
- 10 videos per user per day
- 5 max concurrent generations

## 📝 Notes

### Current Status
This implementation provides the complete UI/UX flow and safety validation system. The actual video generation uses Gemini's current capabilities to generate detailed descriptions of what the video would contain.

### Future Enhancement
When Gemini Veo 3 API becomes publicly available, the `generate_video_description()` method in `video_service.py` can be updated to call the actual video generation API with minimal code changes.

## 🧪 Testing

**Backend Testing:**
```bash
cd backend
fastapi dev app/main.py
# Visit http://localhost:8000/docs for API documentation
```

**Frontend Testing:**
```bash
cd frontend
npm run dev
# Visit http://localhost:5173/video-memento
```

**Test Safety Validation:**
- Try prompts with banned keywords (e.g., "weapon", "violence")
- Verify safety badges appear correctly
- Test AI safety analysis with edge cases

## 📚 Dependencies

**Backend:**
- FastAPI
- Pydantic
- google-generativeai (Gemini SDK)

**Frontend:**
- React 18
- TypeScript
- Framer Motion (animations)
- Shadcn UI
- Lucide React (icons)
- Sonner (toasts)

## 🎯 Next Steps

1. Integrate actual Gemini Veo 3 API when available
2. Implement video storage and CDN delivery
3. Add user authentication and rate limiting
4. Create video gallery/history feature
5. Add social sharing capabilities
6. Implement video download functionality
