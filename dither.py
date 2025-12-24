#!/usr/bin/env python3
"""
Image Dithering Script
Supports multiple dithering algorithms including Floyd-Steinberg, Atkinson, Ordered (Bayer), and Random dithering.
"""

import argparse
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def floyd_steinberg_dither(image_array):
    """
    Apply Floyd-Steinberg dithering algorithm.
    Error diffusion pattern:
          X   7/16
      3/16 5/16 1/16
    """
    height, width = image_array.shape
    output = image_array.copy().astype(float)
    
    for y in range(height):
        for x in range(width):
            old_pixel = output[y, x]
            new_pixel = 255 if old_pixel > 127 else 0
            output[y, x] = new_pixel
            error = old_pixel - new_pixel
            
            # Distribute error to neighboring pixels
            if x + 1 < width:
                output[y, x + 1] += error * 7 / 16
            if y + 1 < height:
                if x > 0:
                    output[y + 1, x - 1] += error * 3 / 16
                output[y + 1, x] += error * 5 / 16
                if x + 1 < width:
                    output[y + 1, x + 1] += error * 1 / 16
    
    return output.astype(np.uint8)


def atkinson_dither(image_array):
    """
    Apply Atkinson dithering algorithm.
    Error diffusion pattern (1/8 each):
          X   1   1
      1   1   1
          1
    """
    height, width = image_array.shape
    output = image_array.copy().astype(float)
    
    for y in range(height):
        for x in range(width):
            old_pixel = output[y, x]
            new_pixel = 255 if old_pixel > 127 else 0
            output[y, x] = new_pixel
            error = old_pixel - new_pixel
            
            # Distribute error to neighboring pixels (1/8 each)
            if x + 1 < width:
                output[y, x + 1] += error / 8
            if x + 2 < width:
                output[y, x + 2] += error / 8
            if y + 1 < height:
                if x > 0:
                    output[y + 1, x - 1] += error / 8
                output[y + 1, x] += error / 8
                if x + 1 < width:
                    output[y + 1, x + 1] += error / 8
            if y + 2 < height:
                output[y + 2, x] += error / 8
    
    return output.astype(np.uint8)


def ordered_dither(image_array, matrix_size=8):
    """
    Apply ordered (Bayer matrix) dithering.
    Uses a threshold matrix to determine pixel values.
    """
    # Bayer matrix patterns
    bayer_matrices = {
        2: np.array([[0, 2],
                     [3, 1]]) / 4 * 255,
        4: np.array([[0,  8,  2,  10],
                     [12, 4,  14, 6],
                     [3,  11, 1,  9],
                     [15, 7,  13, 5]]) / 16 * 255,
        8: np.array([[0,  32, 8,  40, 2,  34, 10, 42],
                     [48, 16, 56, 24, 50, 18, 58, 26],
                     [12, 44, 4,  36, 14, 46, 6,  38],
                     [60, 28, 52, 20, 62, 30, 54, 22],
                     [3,  35, 11, 43, 1,  33, 9,  41],
                     [51, 19, 59, 27, 49, 17, 57, 25],
                     [15, 47, 7,  39, 13, 45, 5,  37],
                     [63, 31, 55, 23, 61, 29, 53, 21]]) / 64 * 255
    }
    
    bayer = bayer_matrices.get(matrix_size, bayer_matrices[8])
    height, width = image_array.shape
    output = np.zeros_like(image_array)
    
    for y in range(height):
        for x in range(width):
            threshold = bayer[y % matrix_size, x % matrix_size]
            output[y, x] = 255 if image_array[y, x] > threshold else 0
    
    return output


def random_dither(image_array):
    """
    Apply random dithering.
    Each pixel is compared against a random threshold.
    """
    height, width = image_array.shape
    random_threshold = np.random.randint(0, 256, (height, width))
    output = np.where(image_array > random_threshold, 255, 0).astype(np.uint8)
    return output


def simple_threshold(image_array, threshold=127):
    """
    Simple binary thresholding (no dithering).
    """
    return np.where(image_array > threshold, 255, 0).astype(np.uint8)


def dither_image(input_path, output_path, method='floyd-steinberg', matrix_size=8, threshold=127):
    """
    Dither an image using the specified method.
    
    Args:
        input_path: Path to input image
        output_path: Path to save dithered image
        method: Dithering method ('floyd-steinberg', 'atkinson', 'ordered', 'random', 'threshold')
        matrix_size: Size of Bayer matrix for ordered dithering (2, 4, or 8)
        threshold: Threshold value for simple thresholding (0-255)
    """
    try:
        # Open and convert image to grayscale
        img = Image.open(input_path)
        
        # Convert to grayscale if not already
        if img.mode != 'L':
            img = img.convert('L')
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Apply dithering algorithm
        if method == 'floyd-steinberg':
            dithered = floyd_steinberg_dither(img_array)
        elif method == 'atkinson':
            dithered = atkinson_dither(img_array)
        elif method == 'ordered':
            dithered = ordered_dither(img_array, matrix_size)
        elif method == 'random':
            dithered = random_dither(img_array)
        elif method == 'threshold':
            dithered = simple_threshold(img_array, threshold)
        else:
            raise ValueError(f"Unknown dithering method: {method}")
        
        # Convert back to PIL Image and save
        result_img = Image.fromarray(dithered)
        result_img.save(output_path)
        
        print(f"✓ Dithered image saved to: {output_path}")
        print(f"  Method: {method}")
        print(f"  Input size: {img.size}")
        print(f"  Output size: {result_img.size}")
        
    except FileNotFoundError:
        print(f"✗ Error: Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error processing image: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Dither images using various algorithms',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Floyd-Steinberg dithering (default)
  %(prog)s input.jpg output.png
  
  # Atkinson dithering
  %(prog)s input.jpg output.png -m atkinson
  
  # Ordered (Bayer) dithering with 4x4 matrix
  %(prog)s input.jpg output.png -m ordered --matrix-size 4
  
  # Random dithering
  %(prog)s input.jpg output.png -m random
  
  # Simple threshold
  %(prog)s input.jpg output.png -m threshold --threshold 128

Available methods:
  floyd-steinberg: Error diffusion dithering (high quality)
  atkinson:        Error diffusion with reduced error spread
  ordered:         Pattern-based dithering using Bayer matrix
  random:          Random threshold dithering
  threshold:       Simple binary thresholding (no dithering)
        '''
    )
    
    parser.add_argument('input', type=str, help='Input image path')
    parser.add_argument('output', type=str, help='Output image path')
    parser.add_argument('-m', '--method', type=str, 
                       choices=['floyd-steinberg', 'atkinson', 'ordered', 'random', 'threshold'],
                       default='floyd-steinberg',
                       help='Dithering method (default: floyd-steinberg)')
    parser.add_argument('--matrix-size', type=int, choices=[2, 4, 8], default=8,
                       help='Bayer matrix size for ordered dithering (default: 8)')
    parser.add_argument('--threshold', type=int, default=127,
                       help='Threshold value for simple thresholding, 0-255 (default: 127)')
    
    args = parser.parse_args()
    
    # Validate input file exists
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"✗ Error: Input file does not exist: {args.input}", file=sys.stderr)
        sys.exit(1)
    
    # Process the image
    dither_image(args.input, args.output, args.method, args.matrix_size, args.threshold)


if __name__ == '__main__':
    main()
