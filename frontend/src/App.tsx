import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Welcome from "./pages/Welcome";
import About from "./pages/About";
import Capture from "./pages/Capture";
import PhotoUpload from "./pages/PhotoUpload";
import VideoCapture from "./pages/VideoCapture";
import VideoMemento from "./pages/VideoMemento";
import AudioCapture from "./pages/AudioCapture";
import Processing from "./pages/Processing";
import Result from "./pages/Result";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Welcome />} />
          <Route path="/about" element={<About />} />
          <Route path="/capture" element={<PhotoUpload />} />
          <Route path="/video-capture" element={<VideoCapture />} />
          <Route path="/video-memento" element={<VideoMemento />} />
          <Route path="/audio-capture" element={<AudioCapture />} />
          <Route path="/processing" element={<Processing />} />
          <Route path="/result" element={<Result />} />
          {/* ADD ALL CUSTOM ROUTES ABOVE THE CATCH-ALL "*" ROUTE */}
          <Route path="*" element={<NotFound />} />
        </Routes>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
