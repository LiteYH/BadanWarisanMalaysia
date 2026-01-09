# Gemini Image Generation Models Guide

## 🚨 Critical Issue Fixed

**Problem:** The code was using `gemini-2.0-flash-exp` which is an **image understanding model** (for analyzing images), NOT an image generation model. This caused output images to be identical to input.

**Solution:** Updated to use `gemini-2.5-flash-image` which supports **text-and-image-to-image** generation.

---

## Available Models for Image-to-Image Generation

### ✅ **Option 1: `gemini-2.5-flash-image` (RECOMMENDED - Currently Implemented)**

**Best for:** Your use case - photo enhancement with heritage styles

**Advantages:**
- ✅ **Fast and efficient** - Lower latency
- ✅ **Cost-effective** - Better for API quota concerns
- ✅ **Text-and-image-to-image** capability
- ✅ Generates enhanced images at 1024px resolution
- ✅ Supports multiple aspect ratios (1:1, 16:9, 9:16, etc.)
- ✅ **Pricing:** $30 per 1M tokens (flat 1290 tokens per image)

**Capabilities:**
- Image editing (add/remove/modify elements)
- Style transfer
- Preserving faces and buildings while adding decorative elements
- Supports up to 3 input images

**Example Usage:**
```python
from google import genai
from PIL import Image

client = genai.Client()

# Load image
image = Image.open('photo.jpg')

# Enhance with heritage style
response = client.models.generate_content(
    model="gemini-2.5-flash-image",
    contents=[
        "Enhance this photo with traditional Malay batik patterns...",
        image
    ]
)

# Extract enhanced image
for part in response.parts:
    if part.inline_data is not None:
        enhanced_image = part.as_image()
        enhanced_image.save("enhanced.jpg")
```

---

### 🔧 **Option 2: `gemini-3-pro-image-preview`**

**Best for:** Professional asset production, complex instructions

**Advantages:**
- Advanced "Thinking" mode for complex edits
- Higher resolution output (1K, 2K, 4K)
- Grounding with Google Search for real-time data
- Supports up to 14 reference images (6 objects + 5 people)
- Better text rendering in images

**Disadvantages:**
- ❌ **Higher cost** - Uses more tokens
- ❌ **Slower** - More computation required

**When to use:**
- Need 2K or 4K resolution output
- Complex multi-image composition
- Professional branding/logo with text
- Real-time data integration (weather, scores, etc.)

**Example Usage:**
```python
response = client.models.generate_content(
    model="gemini-3-pro-image-preview",
    contents=[prompt, image],
    config=types.GenerateContentConfig(
        response_modalities=['TEXT', 'IMAGE'],
        image_config=types.ImageConfig(
            aspect_ratio="16:9",
            image_size="2K"  # 1K, 2K, or 4K
        )
    )
)
```

---

## ❌ Models NOT Suitable for Image Generation

### `gemini-2.0-flash-exp` / `gemini-2.0-flash`
- **Purpose:** Image understanding and analysis ONLY
- **Cannot:** Generate or edit images
- **Use for:** Describing images, answering questions about images, extracting information

### `gemini-1.5-pro` / `gemini-1.5-flash`
- **Purpose:** Text generation and image understanding
- **Cannot:** Generate images
- **Use for:** Chat, document analysis, multimodal understanding

---

## Configuration Options

### Aspect Ratios (Both Models)
```python
aspect_ratios = [
    "1:1",   # Square (1024x1024 for 2.5-flash)
    "16:9",  # Landscape (1344x768)
    "9:16",  # Portrait (768x1344)
    "4:3",   # Traditional photo
    "21:9",  # Ultra-wide
    # ... and more
]
```

### Image Size (Only for gemini-3-pro-image-preview)
```python
image_sizes = ["1K", "2K", "4K"]  # 2.5-flash is fixed at 1K equivalent
```

### Response Modalities
```python
# Return both text and image
response_modalities=['TEXT', 'IMAGE']

# Return only image (no explanation text)
response_modalities=['IMAGE']
```

---

## Cost Comparison

### Gemini 2.5 Flash Image
- **Input:** Free (image input)
- **Output:** $30 per 1M tokens
- **Per Image:** 1290 tokens = ~$0.04 per image
- **1000 images:** ~$40

### Gemini 3 Pro Image Preview
- **Input:** Free (image input)
- **Output:** Higher token cost per image
- **1K resolution:** 1120 tokens per image
- **2K resolution:** 1120 tokens per image  
- **4K resolution:** 2000 tokens per image

---

## What Changed in Your Code

### Before (WRONG):
```python
# This model cannot generate images!
self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

# This returned the original image unchanged
response = self.model.generate_content([prompt, image])
# Result: Same image returned
```

### After (CORRECT):
```python
# This model CAN generate/edit images
self.model = genai.GenerativeModel('gemini-2.5-flash-image')

# This generates an ENHANCED image
response = self.model.generate_content([prompt, image])

# Extract the enhanced image from response
for part in response.parts:
    if part.inline_data is not None:
        enhanced_image = part.as_image()
```

---

## Recommendations for Your Project

### ✅ **Keep Current Implementation** (`gemini-2.5-flash-image`)
1. **Solves the main problem:** Actually enhances images instead of returning originals
2. **API quota friendly:** More images per API credit
3. **Fast processing:** Better user experience
4. **Sufficient quality:** 1024px is good for web display and social sharing

### ⚠️ Only Switch to `gemini-3-pro-image-preview` if:
- Users request higher resolution downloads (2K/4K)
- You need to composite 5+ images together
- You need real-time data (weather, events) in images
- Professional branding with complex text rendering

---

## Testing the Fix

1. **Restart backend server:**
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```

2. **Test with small image first** (to save API quota)

3. **Check the logs:**
   ```
   Photo Enhancement Service initialized with Gemini 2.5 Flash Image
   Enhancing photo with [Style] using Gemini 2.5 Flash Image
   Successfully enhanced photo with [Style]
   ```

4. **Verify output:**
   - Output image should be DIFFERENT from input
   - Should have heritage decorative elements added
   - Original faces/buildings should be preserved

---

## Troubleshooting

### If you still get the same image:
1. Check API response has `inline_data` part
2. Verify API key has image generation permissions
3. Try with a clearer/more specific prompt
4. Check if image size is too large (compress before upload)

### If API quota runs out:
1. Compress images before sending (resize to max 800px)
2. Cache results for same image+style combinations
3. Consider rate limiting (e.g., 5 enhancements per user per day)
4. Upgrade API quota if needed

### If processing is too slow:
1. Current model (2.5-flash) is already the fastest
2. Process images in background queue
3. Show loading animation to users
4. Add timeout handling (already done in Processing.tsx)

---

## References

- [Gemini Image Generation Docs](https://ai.google.dev/gemini-api/docs/image-generation)
- [Model Selection Guide](https://ai.google.dev/gemini-api/docs/image-generation#model-selection)
- [Prompting Strategies](https://ai.google.dev/gemini-api/docs/image-generation#prompting-guide-and-strategies)
