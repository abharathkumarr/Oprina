import React from 'react';

interface BoltBadgeProps {
  variant?: 'white' | 'black' | 'text';
  position?: 'top-right' | 'bottom-right';
  size?: 'small' | 'medium' | 'large';
  className?: string;
}

const BoltBadge: React.FC<BoltBadgeProps> = ({ 
  variant = 'black', 
  position = 'top-right',
  size = 'medium',
  className = ''
}) => {
  // Size configurations
  const sizeConfig = {
    small: { container: 'w-16 h-16', text: 'text-xs', circle: 'w-16 h-16' },
    medium: { container: 'w-20 h-20', text: 'text-sm', circle: 'w-20 h-20' },
    large: { container: 'w-24 h-24', text: 'text-base', circle: 'w-24 h-24' }
  };

  // Position configurations
  const positionConfig = {
    'top-right': 'top-20 right-4',
    'bottom-right': 'bottom-4 right-4'
  };

  // Badge configurations
  const badgeConfig = {
    white: {
      container: 'drop-shadow-lg',
      imageSrc: '/images/badges/white_circle_360x360.png'
    },
    black: {
      container: 'drop-shadow-lg',
      imageSrc: '/images/badges/black_circle_360x360.webp'
    },
    text: {
      container: 'bg-transparent text-white font-bold',
      imageSrc: '/images/badges/logotext_poweredby_360w.png'
    }
  };

  const config = badgeConfig[variant];
  const sizes = sizeConfig[size];

  // Render text-only version
  if (variant === 'text') {
    return (
      <a 
        href="https://bolt.new/" 
        target="_blank" 
        rel="noopener noreferrer"
        className={`
          absolute ${positionConfig[position]} z-[9999] 
          px-3 py-1 rounded-lg backdrop-blur-sm bg-black/20
          hover:bg-black/40 transition-all duration-300
          border border-white/20
          ${className}
        `}
        aria-label="Built with Bolt.new"
      >
        <img 
          src={config.imageSrc}
          alt="Built with Bolt.new"
          className={`${sizes.text} h-auto`}
        />
      </a>
    );
  }

  // Render circular badge version
  return (
    <a 
      href="https://bolt.new/" 
      target="_blank" 
      rel="noopener noreferrer"
      className={`
        absolute ${positionConfig[position]} z-[9999] 
        ${sizes.container} ${config.container}
        hover:scale-110 transition-transform duration-300
        cursor-pointer
        ${className}
      `}
      aria-label="Built with Bolt.new"
    >
      <img 
        src={config.imageSrc}
        alt="Built with Bolt.new"
        className="w-full h-full object-contain bg-transparent"
        style={{ mixBlendMode: 'normal' }}
      />
    </a>
  );
};

export default BoltBadge; 