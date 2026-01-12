import { motion } from "framer-motion";
import { useState } from "react";

interface PromptSuggestion {
  id: string;
  category: string;
  emoji: string;
  text: string;
  description?: string;
}

interface FloatingSuggestionsProps {
  suggestions: PromptSuggestion[];
  onSelect: (text: string) => void;
}

const FloatingSuggestions = ({ suggestions, onSelect }: FloatingSuggestionsProps) => {
  const [hoveredId, setHoveredId] = useState<string | null>(null);

  // Generate consistent positions for bubbles in a grid-like scattered pattern
  const getPosition = (index: number) => {
    const positions = [
      { x: 0, y: 10 },
      { x: 22, y: 8 },
      { x: 44, y: 12 },
      { x: 70, y: 15 },
      { x: 0, y: 32 },
      { x: 14, y: 30 },
      { x: 34, y: 35 },
      { x: 58, y: 30 },
      { x: 4, y: 55 },
      { x: 24, y: 52 },
      { x: 48, y: 58 },
      { x: 64, y: 62 },
    ];
    
    return positions[index % positions.length];
  };

  return (
    <div className="relative w-full h-64 md:h-80 overflow-hidden rounded-xl bg-gradient-to-br from-heritage-cream/30 to-heritage-gold/10 border border-heritage-gold/20">
      {/* Background pattern */}
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(218,165,32,0.05),transparent_50%)]" />
      
      {/* Floating bubbles */}
      {suggestions.slice(0, 12).map((suggestion, index) => {
        const position = getPosition(index);
        
        return (
          <motion.div
            key={suggestion.id}
            className="absolute cursor-pointer"
            style={{
              left: `${position.x}%`,
              top: `${position.y}%`,
            }}
            initial={{ opacity: 0, scale: 0 }}
            animate={{ 
              opacity: 1, 
              scale: 1,
              y: [0, -8, 0],
            }}
            transition={{
              opacity: { duration: 0.5, delay: index * 0.1 },
              scale: { duration: 0.5, delay: index * 0.1 },
              y: {
                duration: 2.5 + (index % 3) * 0.5,
                repeat: Infinity,
                ease: "easeInOut",
              }
            }}
            whileHover={{ scale: 1.15, zIndex: 10 }}
            onHoverStart={() => setHoveredId(suggestion.id)}
            onHoverEnd={() => setHoveredId(null)}
            onClick={() => onSelect(suggestion.text)}
          >
            <div className="relative">
              {/* Main bubble */}
              <div className="
                px-4 py-2 rounded-full 
                bg-gradient-to-r from-heritage-gold/90 to-amber-500/90
                text-heritage-navy shadow-lg backdrop-blur-sm
                border border-white/20
                transition-all duration-300
                hover:shadow-xl hover:from-heritage-gold hover:to-amber-600
              ">
                <div className="flex items-center gap-2 whitespace-nowrap text-sm font-medium">
                  <span className="text-lg">{suggestion.emoji}</span>
                  <span className="hidden md:inline">{suggestion.category}</span>
                  <span className="md:hidden">{suggestion.emoji}</span>
                </div>
              </div>
              
              {/* Tooltip on hover */}
              {hoveredId === suggestion.id && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="
                    absolute top-full mt-2 left-1/2 -translate-x-1/2
                    w-48 p-3 rounded-lg
                    bg-white shadow-xl border border-heritage-gold/30
                    text-xs text-heritage-navy z-20
                  "
                >
                  <p className="font-medium mb-1">{suggestion.text}</p>
                  {suggestion.description && (
                    <p className="text-muted-foreground text-xs">{suggestion.description}</p>
                  )}
                </motion.div>
              )}
            </div>
          </motion.div>
        );
      })}
      
      {/* Instructions */}
      <div className="absolute bottom-4 left-1/2 -translate-x-1/2 text-center">
        <p className="text-sm text-heritage-navy/60 font-medium">
          Click a bubble to use the suggestion ✨
        </p>
      </div>
    </div>
  );
};

export default FloatingSuggestions;
