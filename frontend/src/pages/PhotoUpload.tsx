import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Upload, X, ArrowRight, ImageIcon } from "lucide-react";
import { toast } from "sonner";
import Header from "@/components/Header";

type HeritageStyle = "chinese" | "malay" | "indian";

interface StyleInfo {
  style: HeritageStyle;
  name: string;
  description: string;
  colors: string[];
}

const PhotoUpload = () => {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string>("");
  const [selectedStyle, setSelectedStyle] = useState<HeritageStyle | null>(null);

  const heritageStyles: StyleInfo[] = [
    {
      style: "chinese",
      name: "Chinese Heritage",
      description: "Peranakan tiles, Chinese lanterns, red and gold accents",
      colors: ["Red", "Gold", "Turquoise"]
    },
    {
      style: "malay",
      name: "Malay Heritage",
      description: "Batik patterns, songket textures, wooden carvings",
      colors: ["Gold", "Brown", "Blue", "Green"]
    },
    {
      style: "indian",
      name: "Indian Heritage",
      description: "Mandala motifs, vibrant colors, textile patterns",
      colors: ["Red", "Orange", "Gold", "Turquoise", "Blue"]
    }
  ];

  // Compress image to prevent sessionStorage quota issues
  const compressImage = (file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      
      reader.onload = (e) => {
        const img = new Image();
        img.onload = () => {
          // Create canvas for compression
          const canvas = document.createElement('canvas');
          const ctx = canvas.getContext('2d');
          
          if (!ctx) {
            reject(new Error('Failed to get canvas context'));
            return;
          }

          // Calculate new dimensions (max 1200px width, maintain aspect ratio)
          let width = img.width;
          let height = img.height;
          const maxWidth = 1200;
          
          if (width > maxWidth) {
            height = (height * maxWidth) / width;
            width = maxWidth;
          }

          canvas.width = width;
          canvas.height = height;

          // Draw and compress
          ctx.drawImage(img, 0, 0, width, height);
          
          // Convert to base64 with 85% quality (good balance)
          const compressedDataUrl = canvas.toDataURL('image/jpeg', 0.85);
          
          console.log('📦 Image compressed:');
          console.log('  Original size:', (file.size / 1024).toFixed(2), 'KB');
          console.log('  Compressed size:', (compressedDataUrl.length / 1024).toFixed(2), 'KB');
          console.log('  Dimensions:', width, 'x', height);
          
          resolve(compressedDataUrl);
        };
        
        img.onerror = () => reject(new Error('Failed to load image'));
        img.src = e.target?.result as string;
      };
      
      reader.onerror = () => reject(new Error('Failed to read file'));
      reader.readAsDataURL(file);
    });
  };

  const handleFileSelect = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!file.type.startsWith("image/")) {
      toast.error("Please select an image file (JPEG or PNG)");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      toast.error("Image size must be less than 10MB");
      return;
    }

    try {
      // Show loading state
      toast.loading("Processing your image...", { id: "compress" });
      
      setSelectedFile(file);
      
      // Compress image before storing
      const compressedDataUrl = await compressImage(file);
      setPreviewUrl(compressedDataUrl);
      
      toast.success("Photo uploaded and optimized!", { id: "compress" });
    } catch (error) {
      console.error("❌ Error processing image:", error);
      toast.error("Failed to process image. Please try another photo.", { id: "compress" });
    }
  };

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  const handleContinue = () => {
    console.log("🔵 handleContinue called");
    console.log("🔵 selectedFile:", selectedFile);
    console.log("🔵 selectedStyle:", selectedStyle);
    console.log("🔵 previewUrl length:", previewUrl?.length);
    
    if (!selectedFile || !selectedStyle) {
      console.error("❌ Validation failed - Missing file or style");
      toast.error("Please upload a photo and select a heritage style");
      return;
    }

    if (!previewUrl) {
      console.error("❌ No preview URL available");
      toast.error("Please wait for the image to load");
      return;
    }

    try {
      console.log("✅ Validation passed, setting sessionStorage...");
      sessionStorage.setItem("capturedImage", previewUrl);
      sessionStorage.setItem("selectedFile", JSON.stringify({
        name: selectedFile.name,
        type: selectedFile.type,
        size: selectedFile.size
      }));
      sessionStorage.setItem("heritageStyle", selectedStyle);
      sessionStorage.setItem("mementoType", "photo");
      sessionStorage.setItem("uploadedFile", previewUrl);
      
      console.log("✅ SessionStorage set successfully");
      console.log("🚀 Navigating to /processing...");
      
      // Navigate immediately
      navigate("/processing");
      
    } catch (error) {
      console.error("❌ Error in handleContinue:", error);
      toast.error("Failed to process. Please try again.");
    }
  };

  return (
    <div className="min-h-screen bg-heritage-cream flex flex-col">
      <Header />
      
      <input
        ref={fileInputRef}
        type="file"
        accept="image/jpeg,image/jpg,image/png"
        onChange={handleFileSelect}
        className="hidden"
      />

      <main className="flex-1 batik-pattern p-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-8">
            <h1 className="font-display text-3xl md:text-4xl font-bold text-[#5E4B35] mb-2">
              Photo Memento
            </h1>
            <p className="text-[#1f2b3e]">
              Upload your photo and choose your heritage style
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-8">
            <div className="space-y-4">
              <h2 className="text-xl font-bold text-[#5E4B35] mb-4">
                1. Upload Your Photo
              </h2>
              
              {!previewUrl ? (
                <div
                  onClick={handleUploadClick}
                  className="border-4 border-dashed border-[#D69E2E] rounded-2xl p-12 text-center cursor-pointer hover:bg-white/50 transition-colors bg-white/30"
                >
                  <ImageIcon className="w-16 h-16 mx-auto mb-4 text-[#D69E2E]" />
                  <p className="text-[#5E4B35] font-semibold mb-2">
                    Click to upload your photo
                  </p>
                  <p className="text-sm text-[#1f2b3e]">
                    JPEG or PNG • Max 10MB
                  </p>
                </div>
              ) : (
                <div className="relative">
                  <img
                    src={previewUrl}
                    alt="Preview"
                    className="w-full rounded-2xl shadow-lg"
                  />
                  <Button
                    onClick={() => {
                      setPreviewUrl("");
                      setSelectedFile(null);
                    }}
                    variant="destructive"
                    size="icon"
                    className="absolute top-2 right-2"
                  >
                    <X className="w-4 h-4" />
                  </Button>
                  <Button
                    onClick={handleUploadClick}
                    className="mt-4 w-full"
                    variant="outline"
                  >
                    <Upload className="w-4 h-4 mr-2" />
                    Change Photo
                  </Button>
                </div>
              )}
            </div>

            <div className="space-y-4">
              <h2 className="text-xl font-bold text-[#5E4B35] mb-4">
                2. Choose Heritage Style
              </h2>
              
              <div className="space-y-3">
                {heritageStyles.map((style) => (
                  <button
                    key={style.style}
                    onClick={() => setSelectedStyle(style.style)}
                    className={`w-full text-left p-4 rounded-xl border-2 transition-all ${
                      selectedStyle === style.style
                        ? "border-[#D69E2E] bg-[#D69E2E]/10 shadow-lg"
                        : "border-[#5E4B35]/20 bg-white/50 hover:border-[#D69E2E]/50"
                    }`}
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h3 className="font-bold text-[#5E4B35] mb-1">
                          {style.name}
                        </h3>
                        <p className="text-sm text-[#1f2b3e] mb-2">
                          {style.description}
                        </p>
                        <div className="flex flex-wrap gap-1">
                          {style.colors.map((color) => (
                            <span
                              key={color}
                              className="text-xs px-2 py-1 bg-[#D69E2E]/20 text-[#5E4B35] rounded"
                            >
                              {color}
                            </span>
                          ))}
                        </div>
                      </div>
                      {selectedStyle === style.style && (
                        <div className="ml-2 w-6 h-6 rounded-full bg-[#D69E2E] flex items-center justify-center flex-shrink-0">
                          <svg
                            className="w-4 h-4 text-white"
                            fill="none"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth="2"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                          >
                            <path d="M5 13l4 4L19 7"></path>
                          </svg>
                        </div>
                      )}
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="mt-8 text-center">
            <Button
              onClick={() => {
                console.log("🟢 BUTTON CLICKED!");
                console.log("Button state - File:", !!selectedFile, "Style:", !!selectedStyle);
                handleContinue();
              }}
              disabled={!selectedFile || !selectedStyle}
              size="lg"
              className="bg-[#D69E2E] hover:bg-[#B8860B] text-white px-8 py-6 text-lg font-bold disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 hover:scale-105 shadow-lg"
            >
              Continue to Processing
              <ArrowRight className="ml-2 w-5 h-5" />
            </Button>
          </div>
        </div>
      </main>
    </div>
  );
};

export default PhotoUpload;
