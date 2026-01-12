import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { 
  Upload, X, Video, Wand2, AlertTriangle, 
  CheckCircle2, Clock, Sparkles, Film, Info
} from "lucide-react";
import { toast } from "sonner";
import Header from "@/components/Header";
import FloatingSuggestions from "@/components/FloatingSuggestions";

interface PromptSuggestion {
  id: string;
  category: string;
  emoji: string;
  text: string;
  description?: string;
}

type VideoStyle = "cinematic" | "vibrant" | "nostalgic" | "modern";

interface StyleInfo {
  value: VideoStyle;
  name: string;
  description: string;
  icon: string;
}

const VideoMemento = () => {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string>("");
  const [prompt, setPrompt] = useState<string>("");
  const [duration, setDuration] = useState<number>(10);
  const [selectedStyle, setSelectedStyle] = useState<VideoStyle>("cinematic");
  const [suggestions, setSuggestions] = useState<PromptSuggestion[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);
  const [safetyStatus, setSafetyStatus] = useState<"unknown" | "safe" | "unsafe">("unknown");
  const [safetyMessage, setSafetyMessage] = useState<string>("");
  const [videoResult, setVideoResult] = useState<string | null>(null);
  const [videoDescription, setVideoDescription] = useState<string>("");

  const styles: StyleInfo[] = [
    {
      value: "cinematic",
      name: "Cinematic",
      description: "Dramatic lighting, film-like quality",
      icon: "🎬"
    },
    {
      value: "vibrant",
      name: "Vibrant",
      description: "Colorful, energetic, lively",
      icon: "✨"
    },
    {
      value: "nostalgic",
      name: "Nostalgic",
      description: "Vintage, warm tones, memories",
      icon: "📽️"
    },
    {
      value: "modern",
      name: "Modern",
      description: "Contemporary, sleek, urban",
      icon: "🏙️"
    }
  ];

  // Fetch prompt suggestions on mount
  useEffect(() => {
    fetchSuggestions();
  }, []);

  const fetchSuggestions = async () => {
    try {
      const response = await fetch("http://localhost:8000/api/video-memento/suggestions");
      if (response.ok) {
        const data = await response.json();
        setSuggestions(data.suggestions);
      }
    } catch (error) {
      console.error("Error fetching suggestions:", error);
    }
  };

  // Validate prompt safety when it changes
  useEffect(() => {
    const validatePrompt = async () => {
      if (prompt.length < 5) {
        setSafetyStatus("unknown");
        setSafetyMessage("");
        return;
      }

      try {
        const formData = new FormData();
        formData.append("prompt", prompt);

        const response = await fetch("http://localhost:8000/api/video-memento/validate-prompt", {
          method: "POST",
          body: formData,
        });

        if (response.ok) {
          const data = await response.json();
          setSafetyStatus(data.is_safe ? "safe" : "unsafe");
          setSafetyMessage(data.reason || "");
        }
      } catch (error) {
        console.error("Error validating prompt:", error);
      }
    };

    const debounce = setTimeout(validatePrompt, 500);
    return () => clearTimeout(debounce);
  }, [prompt]);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (!file.type.startsWith("image/")) {
        toast.error("Please select an image file");
        return;
      }

      if (file.size > 10 * 1024 * 1024) {
        toast.error("Image file too large (max 10MB)");
        return;
      }

      setSelectedFile(file);
      const url = URL.createObjectURL(file);
      setPreviewUrl(url);
      toast.success("Image uploaded successfully!");
    }
  };

  const handleSuggestionSelect = (text: string) => {
    setPrompt(text);
    toast.success("Suggestion applied!");
  };

  const handleGenerate = async () => {
    if (!selectedFile) {
      toast.error("Please upload an image first");
      return;
    }

    if (!prompt || prompt.length < 5) {
      toast.error("Please enter a prompt (at least 5 characters)");
      return;
    }

    if (safetyStatus === "unsafe") {
      toast.error("Please modify your prompt to meet content guidelines");
      return;
    }

    setIsGenerating(true);
    setVideoResult(null);

    try {
      const formData = new FormData();
      formData.append("image", selectedFile);
      formData.append("prompt", prompt);
      formData.append("duration", duration.toString());
      formData.append("style", selectedStyle);

      const response = await fetch("http://localhost:8000/api/video-memento/generate", {
        method: "POST",
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        
        if (data.status === "rejected") {
          toast.error(data.message);
        } else {
          toast.success("Video generated successfully!");
          setVideoResult(data.video_url);
          // Store the description from backend if available
          if (data.description) {
            setVideoDescription(data.description);
          }
        }
      } else {
        const error = await response.json();
        toast.error(error.detail || "Failed to generate video");
      }
    } catch (error) {
      console.error("Error generating video:", error);
      toast.error("An error occurred while generating the video");
    } finally {
      setIsGenerating(false);
    }
  };

  const handleRemoveImage = () => {
    setSelectedFile(null);
    setPreviewUrl("");
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  return (
    <div className="min-h-screen batik-pattern">
      <Header />
      
      <main className="container max-w-6xl mx-auto px-4 py-8">
        {/* Page Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-2 mb-3">
            <Film className="w-8 h-8 text-heritage-gold" />
            <h1 className="text-4xl font-display font-bold text-heritage-navy">
              AI Video Memento
            </h1>
          </div>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Transform your photos into stunning AI-generated videos celebrating Malaysian heritage and culture
          </p>
        </div>

        {/* Content Guidelines */}
        <Card className="mb-6 border-yellow-400/50 bg-yellow-50/50">
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-yellow-600" />
              <CardTitle className="text-base">Content Guidelines</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-sm">
              <div className="flex items-start gap-2">
                <CheckCircle2 className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                <span>Celebrate Malaysian culture & heritage</span>
              </div>
              <div className="flex items-start gap-2">
                <CheckCircle2 className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                <span>Family-friendly content</span>
              </div>
              <div className="flex items-start gap-2">
                <X className="w-4 h-4 text-red-600 mt-0.5 flex-shrink-0" />
                <span>No violence or weapons</span>
              </div>
              <div className="flex items-start gap-2">
                <X className="w-4 h-4 text-red-600 mt-0.5 flex-shrink-0" />
                <span>No discrimination or hate</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Left Column: Image Upload & Suggestions */}
          <div className="space-y-6">
            {/* Image Upload */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="w-5 h-5" />
                  Upload Image
                </CardTitle>
                <CardDescription>
                  Upload a photo to transform into a video
                </CardDescription>
              </CardHeader>
              <CardContent>
                {!previewUrl ? (
                  <div
                    onClick={() => fileInputRef.current?.click()}
                    className="
                      border-2 border-dashed border-heritage-gold/40 rounded-xl
                      p-12 text-center cursor-pointer
                      hover:border-heritage-gold hover:bg-heritage-gold/5
                      transition-all duration-300
                    "
                  >
                    <Upload className="w-12 h-12 mx-auto mb-4 text-heritage-gold/60" />
                    <p className="text-sm font-medium text-heritage-navy mb-1">
                      Click to upload image
                    </p>
                    <p className="text-xs text-muted-foreground">
                      PNG, JPG up to 10MB
                    </p>
                  </div>
                ) : (
                  <div className="relative">
                    <img
                      src={previewUrl}
                      alt="Preview"
                      className="w-full h-64 object-cover rounded-lg"
                    />
                    <button
                      onClick={handleRemoveImage}
                      className="
                        absolute top-2 right-2 p-2 rounded-full
                        bg-red-500 text-white hover:bg-red-600
                        transition-colors shadow-lg
                      "
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                )}
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  onChange={handleFileSelect}
                  className="hidden"
                />
              </CardContent>
            </Card>

            {/* Floating Suggestions */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Sparkles className="w-5 h-5" />
                  Malaysian Cultural Suggestions
                </CardTitle>
                <CardDescription>
                  Click a bubble to use the suggestion
                </CardDescription>
              </CardHeader>
              <CardContent>
                <FloatingSuggestions
                  suggestions={suggestions}
                  onSelect={handleSuggestionSelect}
                />
              </CardContent>
            </Card>
          </div>

          {/* Right Column: Prompt & Settings */}
          <div className="space-y-6">
            {/* Prompt Input */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Wand2 className="w-5 h-5" />
                  Video Prompt
                </CardTitle>
                <CardDescription>
                  Describe what you want to see in your video
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label htmlFor="prompt">Your Prompt</Label>
                  <Textarea
                    id="prompt"
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="E.g., Transform into Batu Caves with morning sun rays and birds flying..."
                    className="mt-2 min-h-[100px]"
                    maxLength={500}
                  />
                  <div className="flex items-center justify-between mt-2">
                    <span className="text-xs text-muted-foreground">
                      {prompt.length}/500 characters
                    </span>
                    {safetyStatus === "safe" && (
                      <Badge variant="default" className="bg-green-500">
                        <CheckCircle2 className="w-3 h-3 mr-1" />
                        Safe
                      </Badge>
                    )}
                    {safetyStatus === "unsafe" && (
                      <Badge variant="destructive">
                        <AlertTriangle className="w-3 h-3 mr-1" />
                        Unsafe
                      </Badge>
                    )}
                  </div>
                  {safetyMessage && safetyStatus === "unsafe" && (
                    <Alert variant="destructive" className="mt-2">
                      <AlertDescription className="text-xs">
                        {safetyMessage}
                      </AlertDescription>
                    </Alert>
                  )}
                </div>

                {/* Duration Slider */}
                <div>
                  <Label htmlFor="duration" className="flex items-center gap-2">
                    <Clock className="w-4 h-4" />
                    Video Duration: {duration} seconds
                  </Label>
                  <Slider
                    id="duration"
                    min={10}
                    max={20}
                    step={5}
                    value={[duration]}
                    onValueChange={(value) => setDuration(value[0])}
                    className="mt-3"
                  />
                  <div className="flex justify-between text-xs text-muted-foreground mt-1">
                    <span>10s</span>
                    <span>20s</span>
                  </div>
                </div>

                {/* Style Selection */}
                <div>
                  <Label>Video Style</Label>
                  <div className="grid grid-cols-2 gap-3 mt-2">
                    {styles.map((style) => (
                      <button
                        key={style.value}
                        onClick={() => setSelectedStyle(style.value)}
                        className={`
                          p-3 rounded-lg border-2 text-left transition-all
                          ${
                            selectedStyle === style.value
                              ? "border-heritage-gold bg-heritage-gold/10"
                              : "border-border hover:border-heritage-gold/50"
                          }
                        `}
                      >
                        <div className="text-2xl mb-1">{style.icon}</div>
                        <div className="font-medium text-sm">{style.name}</div>
                        <div className="text-xs text-muted-foreground">
                          {style.description}
                        </div>
                      </button>
                    ))}
                  </div>
                </div>

                {/* Generate Button */}
                <Button
                  onClick={handleGenerate}
                  disabled={!selectedFile || !prompt || safetyStatus === "unsafe" || isGenerating}
                  className="w-full bg-heritage-gold hover:bg-heritage-gold/90 text-white font-medium"
                  size="lg"
                >
                  {isGenerating ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
                      Generating Video...
                    </>
                  ) : (
                    <>
                      <Video className="w-4 h-4 mr-2" />
                      Generate Video
                    </>
                  )}
                </Button>
              </CardContent>
            </Card>

            {/* Video Result */}
            {videoResult && (
              <Card className="border-heritage-gold/50">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-heritage-gold">
                    <CheckCircle2 className="w-5 h-5" />
                    Video Generated!
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  {/* Video Player - Real Video */}
                  <div className="relative rounded-lg overflow-hidden bg-black aspect-video">
                    <video
                      src={`http://localhost:8000${videoResult}`}
                      controls
                      className="w-full h-full"
                      poster={previewUrl}
                    >
                      Your browser does not support the video tag.
                    </video>
                  </div>

                  {/* Video Description */}
                  {videoDescription && (
                    <div className="bg-gradient-to-br from-heritage-cream/50 to-heritage-gold/10 p-4 rounded-lg border border-heritage-gold/20">
                      <div className="flex items-start gap-2 mb-2">
                        <Sparkles className="w-4 h-4 text-heritage-gold mt-1 flex-shrink-0" />
                        <div>
                          <h4 className="font-semibold text-sm text-heritage-navy mb-1">
                            AI Video Description:
                          </h4>
                          <p className="text-sm text-muted-foreground leading-relaxed">
                            {videoDescription}
                          </p>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Info Alert */}
                  <Alert className="bg-green-50 border-green-200">
                    <CheckCircle2 className="w-4 h-4 text-green-600" />
                    <AlertDescription className="text-sm">
                      <strong>Success!</strong> Your video has been generated using Gemini Veo 3 AI. 
                      Click play to watch your Malaysian heritage video!
                    </AlertDescription>
                  </Alert>

                  {/* Action Buttons */}
                  <div className="grid grid-cols-2 gap-3">
                    <Button 
                      variant="outline" 
                      className="w-full"
                      onClick={() => {
                        setVideoResult(null);
                        setVideoDescription("");
                      }}
                    >
                      <Wand2 className="w-4 h-4 mr-2" />
                      Generate Another
                    </Button>
                    <Button 
                      variant="default" 
                      className="w-full bg-heritage-gold hover:bg-heritage-gold/90"
                      onClick={() => {
                        const link = document.createElement('a');
                        link.href = `http://localhost:8000${videoResult}`;
                        link.download = videoResult.split('/').pop() || 'video.mp4';
                        link.click();
                      }}
                    >
                      <Film className="w-4 h-4 mr-2" />
                      Download Video
                    </Button>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default VideoMemento;
