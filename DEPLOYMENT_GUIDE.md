# Deployment Guide - BadanWarisanNegara

## Pre-Deployment Checklist

### ✅ Backend Changes (Completed)
- [x] Cloudinary SDK installed (`requirements.txt`)
- [x] Cloudinary service created
- [x] Photo service updated to use Cloudinary
- [x] Video service updated to use Cloudinary
- [x] API routes return Cloudinary URLs
- [x] Local file storage removed

### ⚠️ Frontend Changes (Required)
You'll need to update your React frontend to use the new API response format.

## Frontend Update Guide

### 1. Update Photo Memento Component

**File:** `frontend/src/pages/PhotoUpload.tsx` (or similar)

**Before:**
```typescript
const response = await fetch('/api/photo/enhance', {
  method: 'POST',
  body: formData
});
const data = await response.json();

// Old: Download from local endpoint
const photoUrl = `/api/photo/download/${data.output_filename}`;
```

**After:**
```typescript
const response = await fetch('/api/photo/enhance', {
  method: 'POST',
  body: formData
});
const data = await response.json();

// New: Direct Cloudinary URL
const photoUrl = data.photo_url; // Already a full URL!
```

### 2. Update Video Memento Component

**File:** `frontend/src/pages/VideoMemento.tsx` (or similar)

**Before:**
```typescript
// Old: Relative URL that needs backend server
const videoUrl = response.video_url; // e.g., "/api/video-memento/videos/video.mp4"
```

**After:**
```typescript
// New: Direct Cloudinary URL
const videoUrl = response.video_url; // e.g., "https://res.cloudinary.com/.../video.mp4"
```

### 3. Update Result Component

**File:** `frontend/src/pages/Result.tsx`

Update any download links or image/video display logic to use direct URLs instead of relative paths.

## Deployment Platforms

### Option 1: Railway (Recommended - Easy)

#### Backend Deployment:
```bash
# 1. Install Railway CLI
npm i -g @railway/cli

# 2. Login
railway login

# 3. Initialize project
cd backend
railway init

# 4. Add environment variables
railway variables set GEMINI_API_KEY=your_key_here
railway variables set CLOUDINARY_CLOUD_NAME=your_name
railway variables set CLOUDINARY_API_KEY=your_key
railway variables set CLOUDINARY_API_SECRET=your_secret

# 5. Deploy
railway up
```

#### Frontend Deployment:
```bash
cd frontend
railway init
railway up
```

### Option 2: Render

#### Backend:
1. Go to https://render.com
2. New → Web Service
3. Connect GitHub repo
4. Settings:
   - **Build Command:** `pip install -r backend/requirements.txt`
   - **Start Command:** `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables in Render dashboard
6. Deploy

#### Frontend:
1. New → Static Site
2. Settings:
   - **Build Command:** `cd frontend && npm install && npm run build`
   - **Publish Directory:** `frontend/dist`
3. Deploy

### Option 3: Heroku

#### Backend:
```bash
# 1. Create Procfile in backend/
echo "web: uvicorn app.main:app --host 0.0.0.0 --port \$PORT" > backend/Procfile

# 2. Create runtime.txt (if needed)
echo "python-3.11.0" > backend/runtime.txt

# 3. Deploy
cd backend
heroku create your-app-name-backend
heroku config:set GEMINI_API_KEY=your_key
heroku config:set CLOUDINARY_CLOUD_NAME=your_name
heroku config:set CLOUDINARY_API_KEY=your_key
heroku config:set CLOUDINARY_API_SECRET=your_secret
git push heroku main
```

#### Frontend:
```bash
cd frontend
heroku create your-app-name-frontend --buildpack mars/create-react-app
git push heroku main
```

### Option 4: Vercel + Backend Serverless

**Not recommended** for this project because:
- Gemini Veo 3 video generation takes 2-10 minutes (exceeds serverless timeout)
- Better to use Railway/Render for backend

## Environment Variables Setup

### Required for ALL platforms:

```env
# Gemini API
GEMINI_API_KEY=your_gemini_key_from_google_ai_studio

# Cloudinary
CLOUDINARY_CLOUD_NAME=your_cloudinary_cloud_name
CLOUDINARY_API_KEY=your_cloudinary_api_key
CLOUDINARY_API_SECRET=your_cloudinary_api_secret

# CORS (update with your frontend URL)
CORS_ORIGINS=["https://your-frontend.com"]
```

## Post-Deployment Steps

### 1. Get Cloudinary Credentials
1. Sign up: https://cloudinary.com/users/register/free
2. Dashboard: https://cloudinary.com/console
3. Copy: Cloud Name, API Key, API Secret

### 2. Test Endpoints

**Health Check:**
```bash
curl https://your-backend.railway.app/api/health
```

**Photo Enhancement:**
```bash
curl -X POST https://your-backend.railway.app/api/photo/enhance \
  -F "photo=@test-photo.jpg" \
  -F "style=chinese"
```

Expected response:
```json
{
  "success": true,
  "message": "Photo enhanced with Chinese Heritage style",
  "style": "chinese",
  "photo_url": "https://res.cloudinary.com/your-cloud/image/upload/...",
  "public_id": "smart-memento/photos/chinese_abc123"
}
```

### 3. Update Frontend API Base URL

**File:** `frontend/src/config.ts` (or similar)

```typescript
export const API_BASE_URL = import.meta.env.PROD 
  ? 'https://your-backend.railway.app'
  : 'http://localhost:8000';
```

### 4. Monitor Cloudinary Usage

Check dashboard: https://cloudinary.com/console/usage
- Storage used
- Bandwidth used
- Transformations used

Free tier limits:
- 25 GB storage
- 25 GB bandwidth/month
- 25,000 transformations/month

## Troubleshooting

### Issue: "CORS error" in frontend
**Solution:** Update `CORS_ORIGINS` in backend environment variables to include your frontend URL:
```env
CORS_ORIGINS=["https://your-frontend-app.vercel.app"]
```

### Issue: "Cloudinary credentials not configured"
**Solution:** Double-check all three Cloudinary variables are set in deployment platform

### Issue: Photos/Videos not loading
**Solution:**
1. Check response contains `photo_url` or `video_url`
2. Verify URL is accessible in browser
3. Check Cloudinary dashboard for uploads

### Issue: "Video generation timeout"
**Solution:**
- Veo 3 can take 2-10 minutes
- Ensure deployment platform allows long-running requests
- Railway: ✅ No timeout
- Render: ✅ 300 seconds default (increase if needed)
- Heroku: ❌ 30 seconds (not suitable for video generation)

## Cost Estimation

### Cloudinary (Free Tier):
- ✅ **FREE** for first 25GB storage + 25GB bandwidth
- Upgrade: ~$89/month for 95GB if needed

### Railway:
- ✅ **FREE** $5 credit/month (enough for hobby projects)
- Paid: $5/month minimum

### Render:
- ✅ **FREE** tier available (with limitations)
- Paid: $7/month for 512MB RAM

### Vercel (Frontend Only):
- ✅ **FREE** for hobby projects
- Great for serving React frontend

## Recommended Architecture

```
┌─────────────────┐
│  Vercel/Netlify │  ← Frontend (React)
│   (Free Tier)   │
└────────┬────────┘
         │
         │ HTTPS
         │
┌────────▼────────┐
│  Railway/Render │  ← Backend (FastAPI)
│   ($5-7/month)  │
└────────┬────────┘
         │
         ├─────────────────┐
         │                 │
┌────────▼────────┐  ┌─────▼────────┐
│  Gemini API     │  │  Cloudinary  │
│  (Google)       │  │  (Free Tier) │
└─────────────────┘  └──────────────┘
```

## Next Steps

1. **Install Cloudinary package:**
   ```bash
   cd backend
   pip install cloudinary
   ```

2. **Get Cloudinary credentials** from https://cloudinary.com/console

3. **Update your `.env` file** with Cloudinary credentials

4. **Test locally:**
   ```bash
   # Backend
   cd backend
   fastapi dev app/main.py
   
   # Frontend (new terminal)
   cd frontend
   npm run dev
   ```

5. **Update frontend code** to use `photo_url` instead of `output_filename`

6. **Choose deployment platform** and follow steps above

7. **Deploy!** 🚀

## Support

Need help? Check:
- [Cloudinary Setup Guide](./CLOUDINARY_SETUP.md)
- Railway Docs: https://docs.railway.app/
- Render Docs: https://render.com/docs
- Cloudinary Support: https://support.cloudinary.com/

Good luck with your deployment! 🎉
