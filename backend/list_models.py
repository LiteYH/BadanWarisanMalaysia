"""
Script to list all available Gemini models
"""
from google import genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: GEMINI_API_KEY not found in .env file")
    exit(1)

# Create client
client = genai.Client(api_key=api_key)

print("=" * 80)
print("LISTING ALL AVAILABLE GEMINI MODELS")
print("=" * 80)

try:
    # List all models
    models = client.models.list()
    
    print(f"\nTotal models found: {len(list(models))}\n")
    
    # Filter and display video generation models
    print("VIDEO GENERATION MODELS:")
    print("-" * 80)
    
    video_models = []
    for model in client.models.list():
        model_name = model.name
        
        # Check if it's a video model
        if 'veo' in model_name.lower() or 'video' in model_name.lower():
            video_models.append(model)
            print(f"\n✅ Model: {model_name}")
            
            # Display supported methods
            if hasattr(model, 'supported_generation_methods'):
                methods = model.supported_generation_methods
                print(f"   Supported methods: {', '.join(methods)}")
            
            # Display description if available
            if hasattr(model, 'description'):
                print(f"   Description: {model.description}")
    
    if not video_models:
        print("\n⚠️  No Veo/Video models found!")
        print("\nShowing ALL available models instead:")
        print("-" * 80)
        
        for model in client.models.list():
            print(f"\n• {model.name}")
            if hasattr(model, 'supported_generation_methods'):
                print(f"  Methods: {', '.join(model.supported_generation_methods)}")
    
    print("\n" + "=" * 80)
    print("RECOMMENDED MODEL NAMES TO TRY:")
    print("=" * 80)
    
    recommendations = [
        "veo-3.1-generate-preview",
        "veo-3-generate-preview", 
        "veo-2",
        "veo-001"
    ]
    
    for rec in recommendations:
        print(f"  - {rec}")
    
    print("\n")

except Exception as e:
    print(f"\n❌ Error listing models: {e}")
    import traceback
    traceback.print_exc()
