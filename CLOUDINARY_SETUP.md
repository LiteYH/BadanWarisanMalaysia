# Cloudinary Integration for BadanWarisanNegara

## Overview
This project now uses **Cloudinary** for cloud-based storage of enhanced photos and generated videos, making it production-ready for deployment on cloud platforms.

## Why Cloudinary?

### Problems with Local Storage:
- ❌ Ephemeral file systems on cloud platforms (Heroku, Railway, Render)
- ❌ Files lost on deployment/restart
- ❌ No file sharing across multiple instances
- ❌ Limited disk space

### Benefits of Cloudinary:
- ✅ Persistent cloud storage
- ✅ Global CDN for fast delivery
- ✅ Automatic image/video optimization
- ✅ Direct URL access (no FileResponse needed)
- ✅ Free tier: 25GB storage + 25GB bandwidth/month

## Setup Instructions

### 1. Create Cloudinary Account
1. Sign up at: https://cloudinary.com/users/register/free
2. Verify your email
3. Go to Dashboard: https://cloudinary.com/console

### 2. Get Your Credentials
From your Cloudinary Dashboard, copy:
- **Cloud Name**
- **API Key**
- **API Secret**

### 3. Configure Environment Variables

Update your `backend/.env` file:
```env
# Cloudinary Configuration
CLOUDINARY_CLOUD_NAME=your_cloud_name_here
CLOUDINARY_API_KEY=your_api_key_here
CLOUDINARY_API_SECRET=your_api_secret_here
```

**Important:** Never commit these credentials to Git! They're already in `.gitignore`.

### 4. Install Dependencies

```bash
cd backend
pip install cloudinary
# Or if using the full requirements:
pip install -r requirements.txt
```

### 5. Verify Integration

Start your FastAPI server:
```bash
fastapi dev app/main.py
```

The Cloudinary service will initialize automatically and log:
```
Cloudinary service initialized for cloud: your_cloud_name
```

## How It Works

### Photo Memento Flow:
1. **Upload** → User uploads photo
2. **Enhance** → Gemini 2.5 Flash Image enhances with heritage style
3. **Upload to Cloudinary** → Enhanced photo stored in cloud
4. **Return URL** → Frontend receives Cloudinary URL
5. **Display** → Photo loads from Cloudinary CDN

### Video Memento Flow:
1. **Upload** → User uploads image
2. **Generate** → Gemini Veo 3 generates video
3. **Save Temporarily** → Video saved locally
4. **Upload to Cloudinary** → Video uploaded to cloud
5. **Cleanup** → Local file deleted
6. **Return URL** → Frontend receives Cloudinary URL

## Cloudinary Folder Structure

```
smart-memento/
├── photos/
│   ├── chinese_abc12345.jpg
│   ├── malay_def67890.jpg
│   └── indian_ghi11223.jpg
└── videos/
    ├── veo3_1234567890.mp4
    └── veo3_0987654321.mp4
```

## API Changes

### Photo Memento Response (Before):
```json
{
  "success": true,
  "message": "Photo enhanced with Chinese Heritage style",
  "style": "chinese",
  "output_filename": "enhanced_chinese_abc123.jpg"
}
```

### Photo Memento Response (After):
```json
{
  "success": true,
  "message": "Photo enhanced with Chinese Heritage style",
  "style": "chinese",
  "photo_url": "https://res.cloudinary.com/your-cloud/image/upload/v123/smart-memento/photos/chinese_abc123.jpg",
  "public_id": "smart-memento/photos/chinese_abc123"
}
```

### Video Memento Response (Before):
```json
{
  "video_url": "/api/video-memento/videos/veo3_video_123.mp4",
  "status": "completed"
}
```

### Video Memento Response (After):
```json
{
  "video_url": "https://res.cloudinary.com/your-cloud/video/upload/v123/smart-memento/videos/veo3_123.mp4",
  "status": "completed"
}
```

## Frontend Updates Required

Update your frontend to use the new response format:

### Photo Component:
```typescript
// Before
const photoUrl = `/api/photo/download/${response.output_filename}`;

// After
const photoUrl = response.photo_url; // Direct Cloudinary URL
```

### Video Component:
```typescript
// Before
const videoUrl = response.video_url; // Relative URL

// After
const videoUrl = response.video_url; // Direct Cloudinary URL
```

## Deployment Checklist

- [ ] Set Cloudinary credentials in deployment platform (e.g., Heroku Config Vars, Railway Variables)
- [ ] Update frontend to use new response format
- [ ] Remove old local file cleanup logic
- [ ] Test photo enhancement in production
- [ ] Test video generation in production
- [ ] Verify Cloudinary storage usage in dashboard

## Cost Management

**Cloudinary Free Tier Limits:**
- 25 GB storage
- 25 GB bandwidth/month
- 25,000 transformations/month

**Tips to Stay Under Limits:**
1. Implement cleanup API to delete old media
2. Set auto-delete policies in Cloudinary (e.g., delete after 30 days)
3. Monitor usage in Cloudinary dashboard
4. Consider upgrading if needed (~$89/month for 95GB)

## Cleanup API

Delete photos from Cloudinary:
```bash
DELETE /api/photo/cleanup/{public_id}
```

Example:
```bash
curl -X DELETE "http://localhost:8000/api/photo/cleanup/smart-memento/photos/chinese_abc123"
```

## Troubleshooting

### Error: "Cloudinary credentials not configured"
**Solution:** Add all three environment variables to `.env`

### Error: "Failed to upload image to Cloudinary"
**Solution:** 
1. Check internet connection
2. Verify API credentials are correct
3. Check Cloudinary account status

### Photos/Videos not appearing
**Solution:**
1. Check Cloudinary dashboard for uploads
2. Verify URL format is correct
3. Check browser console for CORS errors

## Production Platforms

This Cloudinary integration is compatible with:
- ✅ Heroku
- ✅ Railway
- ✅ Render
- ✅ Vercel (backend on serverless)
- ✅ AWS (EC2, ECS, Lambda)
- ✅ Google Cloud Platform
- ✅ Azure

## Additional Resources

- [Cloudinary Documentation](https://cloudinary.com/documentation)
- [Python SDK Reference](https://cloudinary.com/documentation/django_integration)
- [Image Transformations](https://cloudinary.com/documentation/image_transformations)
- [Video Transformations](https://cloudinary.com/documentation/video_manipulation_and_delivery)

## Support

For Cloudinary-specific issues:
- Support: https://support.cloudinary.com/
- Community: https://community.cloudinary.com/
