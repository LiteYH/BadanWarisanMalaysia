# Cloudinary Integration - Quick Start

## What Changed?

Your project now uses **Cloudinary** instead of local file storage for:
- ✅ Enhanced heritage photos
- ✅ Generated Veo 3 videos

This makes your app **deployment-ready** for cloud platforms! 🚀

## Quick Setup (3 Steps)

### Step 1: Get Cloudinary Account (Free)
1. Sign up: https://cloudinary.com/users/register/free
2. Go to dashboard: https://cloudinary.com/console
3. Copy these 3 values:
   - Cloud Name
   - API Key
   - API Secret

### Step 2: Update `.env` File
```bash
cd backend
```

Edit `backend/.env` and add:
```env
CLOUDINARY_CLOUD_NAME=paste_your_cloud_name_here
CLOUDINARY_API_KEY=paste_your_api_key_here
CLOUDINARY_API_SECRET=paste_your_api_secret_here
```

### Step 3: Install Cloudinary
```bash
cd backend
pip install cloudinary
```

Done! Your backend is ready. ✅

## Frontend Updates Needed

Your React frontend needs small updates to use the new API response format.

### Photo Memento - Change Response Field

**Before:**
```typescript
// Old response format
const photoUrl = `/api/photo/download/${response.output_filename}`;
```

**After:**
```typescript
// New response format
const photoUrl = response.photo_url; // Direct Cloudinary URL!
```

### Video Memento - Already Works!

Video URLs are now direct Cloudinary URLs (no changes needed, just works better!).

## API Response Changes

### Photo Enhancement Response

**Before:**
```json
{
  "success": true,
  "message": "Photo enhanced...",
  "style": "chinese",
  "output_filename": "enhanced_chinese_abc123.jpg"  ← OLD
}
```

**After:**
```json
{
  "success": true,
  "message": "Photo enhanced...",
  "style": "chinese",
  "photo_url": "https://res.cloudinary.com/your-cloud/image/upload/v123/smart-memento/photos/chinese_abc123.jpg",  ← NEW
  "public_id": "smart-memento/photos/chinese_abc123"
}
```

### Video Generation Response

**Before:**
```json
{
  "video_url": "/api/video-memento/videos/veo3_video_123.mp4",  ← Relative URL
  "status": "completed"
}
```

**After:**
```json
{
  "video_url": "https://res.cloudinary.com/your-cloud/video/upload/v123/smart-memento/videos/veo3_123.mp4",  ← Full Cloudinary URL
  "status": "completed"
}
```

## Test It Locally

1. **Start backend:**
   ```bash
   cd backend
   fastapi dev app/main.py
   ```

2. **Test photo enhancement:**
   ```bash
   curl -X POST http://localhost:8000/api/photo/enhance \
     -F "photo=@test.jpg" \
     -F "style=chinese"
   ```

3. **Check response** for `photo_url` field with Cloudinary URL

4. **Update frontend** to use `response.photo_url`

5. **Start frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

## Files Changed

### Backend (All Done ✅):
- ✅ `requirements.txt` - Added cloudinary
- ✅ `app/core/config.py` - Added Cloudinary config
- ✅ `app/services/cloudinary_service.py` - **NEW FILE**
- ✅ `app/services/photo_service.py` - Uses Cloudinary
- ✅ `app/services/video_service.py` - Uses Cloudinary
- ✅ `app/api/routes/photo_memento.py` - Returns Cloudinary URLs
- ✅ `app/api/routes/video_memento.py` - Returns Cloudinary URLs
- ✅ `app/schemas/photo_memento.py` - Updated response schema
- ✅ `.env` - Added Cloudinary credentials (UPDATE WITH YOUR VALUES!)
- ✅ `.env.example` - Documented Cloudinary setup

### Frontend (You Need to Update):
- ⚠️ Photo component - Change `output_filename` to `photo_url`
- ℹ️ Video component - Already works (URL is now better!)

## Benefits

### Before (Local Storage):
- ❌ Files lost on deployment restart
- ❌ No file sharing across instances
- ❌ Manual file serving with FileResponse
- ❌ Limited disk space

### After (Cloudinary):
- ✅ Persistent cloud storage
- ✅ Global CDN (fast worldwide)
- ✅ Direct URLs (no server load)
- ✅ Automatic image optimization
- ✅ Free tier: 25GB storage + 25GB bandwidth

## Free Tier Limits

Cloudinary Free Plan:
- 25 GB storage
- 25 GB bandwidth/month
- 25,000 transformations/month

**Perfect for:**
- Testing & development
- Small production apps
- MVP launches

**Need more?** Plans start at $89/month for 95GB.

## Deployment Ready For:

- ✅ Railway
- ✅ Render  
- ✅ Heroku
- ✅ Vercel (frontend)
- ✅ AWS/GCP/Azure
- ✅ Any cloud platform!

## Need Help?

📖 **Detailed Guides:**
- [CLOUDINARY_SETUP.md](./CLOUDINARY_SETUP.md) - Full Cloudinary documentation
- [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) - Step-by-step deployment

🆘 **Troubleshooting:**
- Backend won't start? → Check `.env` has all 3 Cloudinary variables
- Photos not appearing? → Update frontend to use `photo_url` instead of `output_filename`
- CORS errors? → Add your frontend URL to `CORS_ORIGINS` in `.env`

## Next Steps

1. ✅ Get Cloudinary credentials (Step 1 above)
2. ✅ Update `.env` (Step 2 above)
3. ✅ Install cloudinary: `pip install cloudinary`
4. ⚠️ Update frontend to use `photo_url`
5. 🧪 Test locally
6. 🚀 Deploy!

---

**Questions?** Check the full guides or open an issue on GitHub.

**Ready to deploy?** See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for platform-specific instructions.
