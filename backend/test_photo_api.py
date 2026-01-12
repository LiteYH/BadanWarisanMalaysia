"""
Quick test script for Photo Memento API
Run this after starting the backend server to test the photo enhancement endpoints
"""
import requests
import json
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000/api"

def test_get_styles():
    """Test getting all available heritage styles"""
    print("\n" + "="*60)
    print("TEST 1: Get All Available Styles")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/photo/styles")
    
    if response.status_code == 200:
        styles = response.json()
        print(f"✓ Successfully retrieved {len(styles)} styles:")
        for style in styles:
            print(f"\n  Style: {style['style']}")
            print(f"  Name: {style['name']}")
            print(f"  Colors: {', '.join(style['colors'])}")
            print(f"  Patterns: {', '.join(style['patterns'])}")
            print(f"  Mood: {style['mood']}")
    else:
        print(f"✗ Failed to get styles: {response.status_code}")
        print(f"  Response: {response.text}")
    
    return response.status_code == 200

def test_get_style_info(style="chinese"):
    """Test getting specific style information"""
    print("\n" + "="*60)
    print(f"TEST 2: Get {style.title()} Style Information")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/photo/styles/{style}")
    
    if response.status_code == 200:
        style_info = response.json()
        print(f"✓ Successfully retrieved style info:")
        print(f"\n  {json.dumps(style_info, indent=2)}")
    else:
        print(f"✗ Failed to get style info: {response.status_code}")
        print(f"  Response: {response.text}")
    
    return response.status_code == 200

def test_enhance_photo(image_path=None, style="malay"):
    """Test photo enhancement endpoint"""
    print("\n" + "="*60)
    print(f"TEST 3: Enhance Photo with {style.title()} Style")
    print("="*60)
    
    if image_path is None:
        print("⚠ No image path provided. Skipping photo enhancement test.")
        print("  To test photo enhancement, provide an image path:")
        print("  Example: test_enhance_photo('path/to/photo.jpg', 'chinese')")
        return False
    
    image_path = Path(image_path)
    
    if not image_path.exists():
        print(f"✗ Image file not found: {image_path}")
        return False
    
    print(f"  Uploading: {image_path.name}")
    print(f"  Style: {style}")
    
    try:
        with open(image_path, 'rb') as f:
            files = {'photo': (image_path.name, f, 'image/jpeg')}
            data = {'style': style}
            response = requests.post(f"{BASE_URL}/photo/enhance", files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Photo enhanced successfully!")
            print(f"\n  {json.dumps(result, indent=2)}")
            
            # Try to download the enhanced photo
            if result.get('output_filename'):
                download_response = requests.get(
                    f"{BASE_URL}/photo/download/{result['output_filename']}"
                )
                if download_response.status_code == 200:
                    output_path = Path(f"enhanced_{result['output_filename']}")
                    with open(output_path, 'wb') as f:
                        f.write(download_response.content)
                    print(f"\n✓ Enhanced photo saved to: {output_path}")
                else:
                    print(f"\n⚠ Could not download enhanced photo")
            
            return True
        else:
            print(f"✗ Failed to enhance photo: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error during photo enhancement: {str(e)}")
        return False

def test_health_check():
    """Test if the API is running"""
    print("\n" + "="*60)
    print("HEALTH CHECK: Testing API Connection")
    print("="*60)
    
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✓ API is running and healthy!")
            return True
        else:
            print(f"⚠ API returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to API. Make sure the backend is running:")
        print("  cd backend")
        print("  python -m uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"✗ Error connecting to API: {str(e)}")
        return False

def run_all_tests(image_path=None):
    """Run all tests"""
    print("\n" + "="*60)
    print("PHOTO MEMENTO API TEST SUITE")
    print("="*60)
    
    results = []
    
    # Health check
    results.append(("Health Check", test_health_check()))
    
    if not results[-1][1]:
        print("\n" + "="*60)
        print("⚠ API is not running. Please start the backend first.")
        print("="*60)
        return
    
    # Test getting styles
    results.append(("Get All Styles", test_get_styles()))
    
    # Test getting specific style info
    results.append(("Get Style Info", test_get_style_info("chinese")))
    
    # Test photo enhancement (if image provided)
    if image_path:
        results.append(("Enhance Photo", test_enhance_photo(image_path, "malay")))
    else:
        print("\n" + "="*60)
        print("ℹ Photo Enhancement Test Skipped")
        print("="*60)
        print("To test photo enhancement, run:")
        print("  python test_photo_api.py path/to/your/photo.jpg")
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠ {total - passed} test(s) failed")

if __name__ == "__main__":
    import sys
    
    # Check if image path provided as command line argument
    image_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    run_all_tests(image_path)
    
    print("\n" + "="*60)
    print("For interactive testing, visit: http://localhost:8000/docs")
    print("="*60)
