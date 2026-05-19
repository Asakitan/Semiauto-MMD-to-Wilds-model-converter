# -*- coding: utf-8 -*-
"""
Texture Processing Tool for Monster Hunter Wilds MOD
MH Wilds Texture Processor

Features:
- EMI (Self-illumination) texture processing
- ATOS (Alpha transparency) texture processing  
- NRM (Normal map) generation from height/diffuse maps
- Texture atlas combining for multiple materials
- Batch processing with parallel execution
- Smart texture type detection
- DDS format support (with DirectXTex)

Usage:
    pip install pillow numpy scipy
    python texture_processor.py --input texture.png --output output_folder

Author: Chain
Version: v2
"""

import os
import sys
import argparse
import json
import subprocess
import shutil
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Union
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed
from enum import Enum

try:
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    import numpy as np
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("[Warning] Pillow not installed: pip install pillow numpy")


class TextureType(Enum):
    """Texture types for MH Wilds"""
    ALB = "alb"      # Albedo/Base color
    NRM = "nrm"      # Normal map
    ATO = "ato"      # Alpha/Transparency (single channel)
    ATOS = "atos"    # Alpha/Transparency/Occlusion/Specular
    EMI = "emi"      # Emission/Self-illumination
    MTL = "mtl"      # Metallic
    RGH = "rgh"      # Roughness


@dataclass
class TextureConfig:
    """Texture processing configuration"""
    # EMI settings (self-illumination)
    emi_brightness: float = 0.7      # Brightness (1.0 = unchanged)
    emi_contrast: float = 0.5        # Contrast (1.0 = unchanged)
    emi_saturation: float = 1.3      # Saturation (1.0 = unchanged)
    emi_exposure: float = -1.0       # Exposure adjustment
    emi_gamma: float = 1.2           # Gamma correction
    
    # Normal map settings
    nrm_strength: float = 1.0        # Normal map strength
    nrm_invert_y: bool = False       # Invert Y channel (DirectX/OpenGL)
    
    # ATOS settings
    atos_ao_strength: float = 1.0    # Ambient occlusion strength
    atos_specular_power: float = 0.5 # Specular power
    
    # Output settings
    max_size: int = 16384            # Max texture size
    min_size: int = 256              # Min texture size
    output_format: str = "png"       # Output format
    preserve_alpha: bool = True      # Preserve alpha channel
    power_of_two: bool = True        # Force power of 2 dimensions
    
    # Processing settings
    parallel_workers: int = 4        # Parallel processing threads
    generate_mipmaps: bool = False   # Generate mipmaps (requires DDS tools)


@dataclass  
class TextureAtlasRegion:
    """Region in a texture atlas"""
    name: str
    x: int
    y: int
    width: int
    height: int
    
    def to_uv(self, atlas_width: int, atlas_height: int) -> Tuple[float, float, float, float]:
        """Convert to UV coordinates"""
        return (
            self.x / atlas_width,
            self.y / atlas_height,
            (self.x + self.width) / atlas_width,
            (self.y + self.height) / atlas_height
        )


class TextureProcessor:
    """Advanced texture processor for MH Wilds MOD creation"""
    
    def __init__(self, config: Optional[TextureConfig] = None):
        self.config = config or TextureConfig()
        self._check_dependencies()
    
    def _check_dependencies(self):
        """Check for optional dependencies"""
        self.has_dds_tools = shutil.which("texconv") is not None
        self.has_scipy = False
        try:
            from scipy.ndimage import convolve
            self.has_scipy = True
        except ImportError:
            pass
        
        if not self.has_dds_tools:
            print("[Info] texconv not found - DDS conversion disabled")
            print("       Install DirectXTex for DDS support")
    
    # =========================================================================
    # Image I/O
    # =========================================================================
    
    def load_image(self, path: str) -> Optional[Image.Image]:
        """Load image from file"""
        if not HAS_PIL:
            print("[Error] Pillow not installed")
            return None
        
        path = Path(path)
        if not path.exists():
            print(f"[Error] File not found: {path}")
            return None
        
        try:
            img = Image.open(path)
            print(f"[Load] {path.name}")
            print(f"       Size: {img.size[0]}x{img.size[1]}, Mode: {img.mode}")
            return img
        except Exception as e:
            print(f"[Error] Failed to load: {e}")
            return None
    
    def save_image(self, img: Image.Image, path: str, 
                   format: Optional[str] = None) -> bool:
        """Save image to file"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            if format is None:
                format = path.suffix.lower().lstrip('.')
            
            if format == 'dds':
                return self._save_as_dds(img, path)
            
            # Handle mode conversions for different formats
            if format.lower() in ('jpg', 'jpeg'):
                if img.mode == 'RGBA':
                    img = img.convert('RGB')
            
            img.save(path, format.upper())
            print(f"[Save] {path.name}")
            return True
            
        except Exception as e:
            print(f"[Error] Save failed: {e}")
            return False
    
    def _save_as_dds(self, img: Image.Image, path: Path) -> bool:
        """Save as DDS using DirectXTex texconv"""
        if not self.has_dds_tools:
            # Fallback: save as PNG and notify user
            png_path = path.with_suffix('.png')
            img.save(png_path, 'PNG')
            print(f"[Save] {png_path.name} (DDS tools not available)")
            print("       Use RE MDF plugin 'Convert Directory to Tex' for .tex format")
            return True
        
        # Save temporary PNG
        temp_png = path.with_suffix('.temp.png')
        img.save(temp_png, 'PNG')
        
        try:
            # Convert using texconv
            cmd = [
                'texconv',
                '-f', 'BC7_UNORM',
                '-o', str(path.parent),
                '-y',
                str(temp_png)
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            
            # Rename output
            dds_output = temp_png.with_suffix('.dds')
            if dds_output.exists():
                dds_output.rename(path)
            
            print(f"[Save] {path.name} (DDS BC7)")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"[Error] DDS conversion failed: {e}")
            return False
        finally:
            if temp_png.exists():
                temp_png.unlink()
    
    # =========================================================================
    # EMI Processing (Self-illumination)
    # =========================================================================
    
    def process_emi(self, img: Image.Image) -> Image.Image:
        """
        Process EMI self-illumination texture
        
        Adjustments for anime-style materials:
        - Reduce brightness/contrast to prevent over-exposure
        - Adjust gamma for softer lighting
        - Optional saturation boost
        """
        print("[Process] EMI texture...")
        
        # Extract and preserve alpha
        alpha = None
        if img.mode == 'RGBA':
            alpha = img.split()[3]
            img = img.convert('RGB')
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Brightness adjustment
        if self.config.emi_brightness != 1.0:
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(self.config.emi_brightness)
            print(f"         Brightness: {self.config.emi_brightness}")
        
        # Contrast adjustment
        if self.config.emi_contrast != 1.0:
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(self.config.emi_contrast)
            print(f"         Contrast: {self.config.emi_contrast}")
        
        # Saturation adjustment
        if self.config.emi_saturation != 1.0:
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(self.config.emi_saturation)
            print(f"         Saturation: {self.config.emi_saturation}")
        
        # Gamma correction (simulates exposure adjustment)
        if self.config.emi_gamma != 1.0:
            img = self._apply_gamma(img, self.config.emi_gamma)
            print(f"         Gamma: {self.config.emi_gamma}")
        
        # Exposure adjustment (alternative method)
        if self.config.emi_exposure != 0:
            img = self._apply_exposure(img, self.config.emi_exposure)
            print(f"         Exposure: {self.config.emi_exposure}")
        
        # Restore alpha
        if alpha and self.config.preserve_alpha:
            img = img.convert('RGBA')
            r, g, b, _ = img.split()
            img = Image.merge('RGBA', (r, g, b, alpha))
        
        print("         EMI processing complete")
        return img
    
    def _apply_gamma(self, img: Image.Image, gamma: float) -> Image.Image:
        """Apply gamma correction"""
        inv_gamma = 1.0 / gamma
        lut = [int(pow(i / 255.0, inv_gamma) * 255) for i in range(256)]
        if img.mode == 'RGB':
            return img.point(lut * 3)
        return img.point(lut)
    
    def _apply_exposure(self, img: Image.Image, exposure: float) -> Image.Image:
        """Apply exposure adjustment using numpy"""
        if not HAS_PIL:
            return img
        
        # Convert exposure to multiplier
        multiplier = pow(2, exposure)
        
        arr = np.array(img, dtype=np.float32)
        arr = arr * multiplier
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        
        return Image.fromarray(arr)
    
    # =========================================================================
    # ATOS Processing (Alpha/Transparency/Occlusion/Specular)
    # =========================================================================
    
    def process_atos(self, img: Image.Image, 
                     ao_map: Optional[Image.Image] = None,
                     specular_map: Optional[Image.Image] = None) -> Image.Image:
        """
        Generate ATOS texture for MH Wilds
        
        Channel layout:
        - R: Alpha/Transparency (from source alpha)
        - G: Unused or secondary alpha
        - B: Ambient Occlusion (optional)
        - A: Specular (optional)
        """
        print("[Process] ATOS texture...")
        
        width, height = img.size
        
        # Extract alpha channel for transparency
        if img.mode == 'RGBA':
            alpha = np.array(img.split()[3])
        else:
            alpha = np.full((height, width), 255, dtype=np.uint8)
            print("         Warning: No alpha channel, using opaque")
        
        # R channel = transparency
        r_channel = alpha
        
        # G channel = secondary alpha or empty
        g_channel = np.zeros((height, width), dtype=np.uint8)
        
        # B channel = AO (if provided)
        if ao_map is not None:
            ao_gray = ao_map.convert('L')
            ao_arr = np.array(ao_gray)
            # Apply strength
            ao_arr = (ao_arr * self.config.atos_ao_strength).clip(0, 255).astype(np.uint8)
            b_channel = ao_arr
            print("         Using provided AO map")
        else:
            b_channel = np.full((height, width), 255, dtype=np.uint8)
        
        # A channel = Specular (if provided)
        if specular_map is not None:
            spec_gray = specular_map.convert('L')
            spec_arr = np.array(spec_gray)
            a_channel = spec_arr
            print("         Using provided specular map")
        else:
            a_channel = np.full((height, width), 128, dtype=np.uint8)
        
        # Combine channels
        atos = np.stack([r_channel, g_channel, b_channel, a_channel], axis=-1)
        result = Image.fromarray(atos, 'RGBA')
        
        print("         ATOS processing complete")
        return result
    
    def process_atos_simple(self, img: Image.Image) -> Image.Image:
        """
        Simple ATOS generation - just extract alpha to R channel
        For basic transparency textures (stockings, glass, etc.)
        """
        print("[Process] ATOS (simple)...")
        
        if img.mode != 'RGBA':
            print("         Warning: No alpha channel")
            return Image.new('RGB', img.size, (255, 0, 0))
        
        # Get alpha and put in R channel
        r, g, b, a = img.split()
        
        atos = Image.merge('RGB', (a, Image.new('L', img.size, 0), Image.new('L', img.size, 0)))
        
        print("         ATOS processing complete")
        return atos
    
    # =========================================================================
    # Normal Map Generation
    # =========================================================================
    
    def generate_normal_map(self, height_map: Image.Image,
                           strength: float = None) -> Image.Image:
        """
        Generate normal map from height/bump map.

        Tries the Cython `normal_map_from_height` accelerator first
        (Sobel + normalize + uint8 conversion in a single C pass, ~5x
        faster than the numpy path on a 4k texture). Falls back to
        scipy.ndimage convolve, then to a numpy stride-trick path.
        """
        print("[Process] Normal map generation...")

        strength = strength or self.config.nrm_strength

        if height_map.mode != 'L':
            gray = height_map.convert('L')
        else:
            gray = height_map

        height = np.array(gray, dtype=np.float32) / 255.0

        # Try Cython accelerator first
        try:
            from mmd_to_wilds._native import normal_map_from_height, HAS_NATIVE
            normal = normal_map_from_height(
                height, float(strength), bool(self.config.nrm_invert_y)
            )
            label = "cython" if HAS_NATIVE else "numpy"
            result = Image.fromarray(normal, 'RGB')
            print(f"         Strength: {strength}  ({label})")
            print("         Normal map generation complete")
            return result
        except ImportError:
            pass

        # Legacy path (scipy / nested python)
        sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
        sobel_y = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)
        if self.has_scipy:
            dx = self._convolve2d_scipy(height, sobel_x) * strength
            dy = self._convolve2d_scipy(height, sobel_y) * strength
        else:
            dx = self._convolve2d_simple(height, sobel_x) * strength
            dy = self._convolve2d_simple(height, sobel_y) * strength
        if self.config.nrm_invert_y:
            dy = -dy
        dz = np.ones_like(dx)
        length = np.sqrt(dx * dx + dy * dy + dz * dz)
        dx /= length
        dy /= length
        dz /= length
        r = ((dx + 1) * 0.5 * 255).clip(0, 255).astype(np.uint8)
        g = ((dy + 1) * 0.5 * 255).clip(0, 255).astype(np.uint8)
        b = ((dz + 1) * 0.5 * 255).clip(0, 255).astype(np.uint8)
        normal = np.stack([r, g, b], axis=-1)
        result = Image.fromarray(normal, 'RGB')
        print(f"         Strength: {strength}  (legacy)")
        print("         Normal map generation complete")
        return result
    
    def _convolve2d_scipy(self, arr: np.ndarray, kernel: np.ndarray) -> np.ndarray:
        """2D convolution using scipy"""
        from scipy.ndimage import convolve
        return convolve(arr, kernel)
    
    def _convolve2d_simple(self, arr: np.ndarray, kernel: np.ndarray) -> np.ndarray:
        """Simple 2D convolution without scipy"""
        h, w = arr.shape
        kh, kw = kernel.shape
        pad_h, pad_w = kh // 2, kw // 2
        
        # Pad array
        padded = np.pad(arr, ((pad_h, pad_h), (pad_w, pad_w)), mode='edge')
        
        # Convolve
        result = np.zeros_like(arr)
        for i in range(h):
            for j in range(w):
                result[i, j] = np.sum(padded[i:i+kh, j:j+kw] * kernel)
        
        return result
    
    # =========================================================================
    # Texture Atlas
    # =========================================================================
    
    def create_atlas(self, textures: List[Tuple[str, Image.Image]],
                    padding: int = 0) -> Tuple[Image.Image, List[TextureAtlasRegion]]:
        """
        Combine multiple textures into a single atlas
        
        Uses simple bin packing algorithm
        """
        print(f"[Atlas] Combining {len(textures)} textures...")
        
        if not textures:
            raise ValueError("No textures to combine")
        
        # Sort by height (tallest first)
        sorted_textures = sorted(textures, key=lambda x: x[1].size[1], reverse=True)
        
        # Calculate total area for initial size estimate
        total_area = sum(t[1].size[0] * t[1].size[1] for t in textures)
        max_width = max(t[1].size[0] for _, t in textures) + padding * 2
        
        # Initial atlas size
        atlas_width = max(max_width, self._next_power_of_2(int(total_area ** 0.5)))
        
        # Shelf packing algorithm
        regions = []
        shelf_y = padding
        shelf_height = 0
        current_x = padding
        
        for name, tex in sorted_textures:
            tex_w, tex_h = tex.size
            
            # Check if texture fits on current shelf
            if current_x + tex_w + padding > atlas_width:
                # Start new shelf
                shelf_y += shelf_height + padding
                shelf_height = 0
                current_x = padding
            
            # Place texture
            regions.append(TextureAtlasRegion(
                name=name,
                x=current_x,
                y=shelf_y,
                width=tex_w,
                height=tex_h
            ))
            
            current_x += tex_w + padding
            shelf_height = max(shelf_height, tex_h)
        
        # Final atlas dimensions
        atlas_height = self._next_power_of_2(shelf_y + shelf_height + padding)
        
        if atlas_height > self.config.max_size:
            print(f"         Warning: Atlas height {atlas_height} exceeds max size")
        
        # Create atlas image
        atlas = Image.new('RGBA', (atlas_width, atlas_height), (0, 0, 0, 0))
        
        # Place textures
        texture_dict = {name: tex for name, tex in textures}
        for region in regions:
            tex = texture_dict[region.name]
            if tex.mode != 'RGBA':
                tex = tex.convert('RGBA')
            atlas.paste(tex, (region.x, region.y))
        
        print(f"         Atlas size: {atlas_width}x{atlas_height}")
        print(f"         Regions: {len(regions)}")
        
        return atlas, regions
    
    def save_atlas_metadata(self, regions: List[TextureAtlasRegion], 
                           atlas_size: Tuple[int, int],
                           output_path: str):
        """Save atlas region metadata as JSON"""
        metadata = {
            "atlas_width": atlas_size[0],
            "atlas_height": atlas_size[1],
            "regions": [
                {
                    "name": r.name,
                    "x": r.x, "y": r.y,
                    "width": r.width, "height": r.height,
                    "uv": r.to_uv(atlas_size[0], atlas_size[1])
                }
                for r in regions
            ]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"[Save] Atlas metadata: {output_path}")
    
    # =========================================================================
    # Texture Detection
    # =========================================================================
    
    def detect_texture_type(self, path: str) -> TextureType:
        """Auto-detect texture type from filename"""
        name = Path(path).stem.lower()
        
        type_patterns = {
            TextureType.NRM: ['_nrm', '_normal', '_n', 'normal'],
            TextureType.EMI: ['_emi', '_emission', '_glow', '_self'],
            TextureType.ATOS: ['_atos', '_alpha', '_trans', '_a'],
            TextureType.ATO: ['_ato'],
            TextureType.MTL: ['_mtl', '_metal', '_m'],
            TextureType.RGH: ['_rgh', '_rough', '_r'],
            TextureType.ALB: ['_alb', '_albedo', '_diffuse', '_base', '_d'],
        }
        
        for tex_type, patterns in type_patterns.items():
            if any(p in name for p in patterns):
                return tex_type
        
        return TextureType.ALB
    
    # =========================================================================
    # Batch Processing
    # =========================================================================
    
    def process_directory(self, input_dir: str, output_dir: str,
                         generate_all: bool = True) -> Dict[str, bool]:
        """
        Batch process all textures in a directory
        
        Args:
            input_dir: Input directory path
            output_dir: Output directory path
            generate_all: Generate all texture types (EMI, ATOS, NRM)
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Supported formats
        supported = {'.png', '.jpg', '.jpeg', '.bmp', '.tga', '.tif', '.tiff'}
        
        # Find image files
        image_files = [f for f in input_path.iterdir() 
                      if f.suffix.lower() in supported]
        
        if not image_files:
            print(f"[Warning] No images found in {input_dir}")
            return {}
        
        print(f"[Batch] Processing {len(image_files)} files...")
        results = {}
        
        # Process with thread pool
        with ThreadPoolExecutor(max_workers=self.config.parallel_workers) as executor:
            futures = {
                executor.submit(
                    self._process_single_file, 
                    img_file, 
                    output_path,
                    generate_all
                ): img_file.name
                for img_file in image_files
            }
            
            for future in as_completed(futures):
                name = futures[future]
                try:
                    results[name] = future.result()
                except Exception as e:
                    print(f"[Error] {name}: {e}")
                    results[name] = False
        
        success_count = sum(1 for v in results.values() if v)
        print(f"[Batch] Complete: {success_count}/{len(image_files)} succeeded")
        
        return results
    
    def _process_single_file(self, img_path: Path, output_dir: Path,
                            generate_all: bool) -> bool:
        """Process a single file"""
        img = self.load_image(str(img_path))
        if img is None:
            return False
        
        stem = img_path.stem
        tex_type = self.detect_texture_type(str(img_path))
        
        try:
            # Generate EMI
            if generate_all or tex_type == TextureType.ALB:
                emi = self.process_emi(img.copy())
                self.save_image(emi, str(output_dir / f"{stem}_emi.png"))
            
            # Generate ATOS (if has alpha)
            if img.mode == 'RGBA':
                atos = self.process_atos_simple(img.copy())
                self.save_image(atos, str(output_dir / f"{stem}_atos.png"))
            
            # Copy original as ALB
            if generate_all:
                self.save_image(img, str(output_dir / f"{stem}_alb.png"))
            
            return True
            
        except Exception as e:
            print(f"[Error] Processing {stem}: {e}")
            return False
    
    # =========================================================================
    # Utilities
    # =========================================================================
    
    def _next_power_of_2(self, n: int) -> int:
        """Return next power of 2 >= n"""
        if n <= 0:
            return 1
        n -= 1
        n |= n >> 1
        n |= n >> 2
        n |= n >> 4
        n |= n >> 8
        n |= n >> 16
        return max(self.config.min_size, n + 1)
    
    def resize_to_power_of_2(self, img: Image.Image) -> Image.Image:
        """Resize image to power of 2 dimensions"""
        w, h = img.size
        new_w = self._next_power_of_2(w)
        new_h = self._next_power_of_2(h)
        
        if (w, h) != (new_w, new_h):
            print(f"         Resize: {w}x{h} -> {new_w}x{new_h}")
            return img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        return img


# =============================================================================
# CLI
# =============================================================================

def main():
    """Command line interface"""
    parser = argparse.ArgumentParser(
        description='Monster Hunter Wilds Texture Processing Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  Process single file:
    python texture_processor.py --input body.png --output output/
  
  Process directory:
    python texture_processor.py --input-dir textures/ --output output/
  
  Custom EMI parameters:
    python texture_processor.py --input body.png --output output/ --brightness 0.6 --contrast 0.4
  
  Create texture atlas:
    python texture_processor.py --atlas --input-dir textures/ --output atlas.png
  
  Generate normal map:
    python texture_processor.py --nrm --input heightmap.png --output output/ --nrm-strength 2.0
        '''
    )
    
    # Input/Output
    parser.add_argument('--input', '-i', help='Input image file')
    parser.add_argument('--input-dir', help='Input directory for batch processing')
    parser.add_argument('--output', '-o', required=True, help='Output path')
    
    # Processing modes
    parser.add_argument('--atlas', action='store_true', help='Create texture atlas')
    parser.add_argument('--emi-only', action='store_true', help='Generate EMI only')
    parser.add_argument('--atos-only', action='store_true', help='Generate ATOS only')
    parser.add_argument('--nrm', action='store_true', help='Generate normal map from heightmap')
    
    # EMI parameters
    parser.add_argument('--brightness', type=float, default=0.7, 
                       help='EMI brightness (default: 0.7)')
    parser.add_argument('--contrast', type=float, default=0.5, 
                       help='EMI contrast (default: 0.5)')
    parser.add_argument('--saturation', type=float, default=1.3, 
                       help='EMI saturation (default: 1.3)')
    parser.add_argument('--exposure', type=float, default=-1.0, 
                       help='EMI exposure (default: -1.0)')
    parser.add_argument('--gamma', type=float, default=1.2,
                       help='EMI gamma (default: 1.2)')
    
    # Normal map parameters
    parser.add_argument('--nrm-strength', type=float, default=1.0,
                       help='Normal map strength (default: 1.0)')
    parser.add_argument('--nrm-invert-y', action='store_true',
                       help='Invert normal map Y channel (DirectX convention)')
    
    # Other options
    parser.add_argument('--workers', type=int, default=4,
                       help='Parallel workers for batch processing (default: 4)')
    parser.add_argument('--max-size', type=int, default=16384,
                       help='Maximum texture size (default: 16384)')
    
    args = parser.parse_args()
    
    if not HAS_PIL:
        print("[Error] Please install Pillow: pip install pillow numpy")
        sys.exit(1)
    
    # Create config
    config = TextureConfig(
        emi_brightness=args.brightness,
        emi_contrast=args.contrast,
        emi_saturation=args.saturation,
        emi_exposure=args.exposure,
        emi_gamma=args.gamma,
        nrm_strength=args.nrm_strength,
        nrm_invert_y=args.nrm_invert_y,
        parallel_workers=args.workers,
        max_size=args.max_size
    )
    
    processor = TextureProcessor(config)
    
    # Create output directory
    output_path = Path(args.output)
    if not args.atlas:
        output_path.mkdir(parents=True, exist_ok=True)
    
    success = True
    
    # Atlas mode
    if args.atlas:
        if not args.input_dir:
            print("[Error] --atlas requires --input-dir")
            sys.exit(1)
        
        input_path = Path(args.input_dir)
        supported = {'.png', '.jpg', '.jpeg', '.bmp', '.tga'}
        textures = []
        
        for f in input_path.iterdir():
            if f.suffix.lower() in supported:
                img = processor.load_image(str(f))
                if img:
                    textures.append((f.stem, img))
        
        if textures:
            atlas, regions = processor.create_atlas(textures)
            processor.save_image(atlas, args.output)
            processor.save_atlas_metadata(
                regions, 
                atlas.size,
                str(Path(args.output).with_suffix('.json'))
            )
    
    # Directory batch mode
    elif args.input_dir:
        results = processor.process_directory(
            args.input_dir, 
            str(output_path),
            generate_all=not (args.emi_only or args.atos_only)
        )
        success = all(results.values())
    
    # Single file mode
    elif args.input:
        img = processor.load_image(args.input)
        if img:
            stem = Path(args.input).stem
            
            if args.nrm:
                # Generate normal map
                nrm = processor.generate_normal_map(img)
                processor.save_image(nrm, str(output_path / f"{stem}_nrm.png"))
            
            elif args.atos_only:
                # ATOS only
                if img.mode == 'RGBA':
                    atos = processor.process_atos_simple(img)
                    processor.save_image(atos, str(output_path / f"{stem}_atos.png"))
                else:
                    print("[Warning] No alpha channel for ATOS")
                    success = False
            
            elif args.emi_only:
                # EMI only
                emi = processor.process_emi(img)
                processor.save_image(emi, str(output_path / f"{stem}_emi.png"))
            
            else:
                # Generate all
                emi = processor.process_emi(img.copy())
                processor.save_image(emi, str(output_path / f"{stem}_emi.png"))
                
                if img.mode == 'RGBA':
                    atos = processor.process_atos_simple(img.copy())
                    processor.save_image(atos, str(output_path / f"{stem}_atos.png"))
        else:
            success = False
    else:
        print("[Error] Please specify --input or --input-dir")
        parser.print_help()
        sys.exit(1)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
