"""
Test script for Video Memento API endpoints
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/video-memento"


def test_health():
    """Test health endpoint"""
    print("\n🔍 Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200
    print("✅ Health check passed!")


def test_suggestions():
    """Test prompt suggestions endpoint"""
    print("\n🔍 Testing suggestions endpoint...")
    response = requests.get(f"{BASE_URL}/suggestions")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total suggestions: {data['total']}")
    print(f"First suggestion: {data['suggestions'][0]}")
    assert response.status_code == 200
    assert data['total'] > 0
    print("✅ Suggestions endpoint passed!")


def test_validate_safe_prompt():
    """Test prompt validation with safe content"""
    print("\n🔍 Testing safe prompt validation...")
    prompt = "Transform into Batu Caves with morning sun rays and birds"
    response = requests.post(
        f"{BASE_URL}/validate-prompt",
        data={"prompt": prompt}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    assert response.status_code == 200
    assert data['is_safe'] == True
    print("✅ Safe prompt validation passed!")


def test_validate_unsafe_prompt():
    """Test prompt validation with unsafe content"""
    print("\n🔍 Testing unsafe prompt validation...")
    prompt = "Add weapons and violence to the scene"
    response = requests.post(
        f"{BASE_URL}/validate-prompt",
        data={"prompt": prompt}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    assert response.status_code == 200
    assert data['is_safe'] == False
    print("✅ Unsafe prompt validation passed!")


def test_generate_video():
    """Test video generation endpoint"""
    print("\n🔍 Testing video generation...")
    
    # Create a simple test image file
    import io
    from PIL import Image
    
    # Create a simple colored image
    img = Image.new('RGB', (512, 512), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    files = {
        'image': ('test.jpg', img_bytes, 'image/jpeg')
    }
    data = {
        'prompt': 'Transform into Batu Caves with morning sun rays',
        'duration': '10',
        'style': 'cinematic'
    }
    
    response = requests.post(
        f"{BASE_URL}/generate",
        files=files,
        data=data
    )
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    assert response.status_code == 200
    assert result['status'] in ['completed', 'rejected']
    print("✅ Video generation endpoint passed!")


if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Testing Video Memento API")
    print("=" * 60)
    
    try:
        test_health()
        test_suggestions()
        test_validate_safe_prompt()
        test_validate_unsafe_prompt()
        test_generate_video()
        
        print("\n" + "=" * 60)
        print("✅ All tests passed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
