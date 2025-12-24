#!/usr/bin/env python3
"""
Batch dithering script - process multiple images at once
"""

import argparse
import sys
from pathlib import Path
from dither import dither_image


def batch_dither(input_dir, output_dir, method='floyd-steinberg', matrix_size=8, threshold=127, extensions=None):
    """
    Process all images in a directory.
    
    Args:
        input_dir: Directory containing input images
        output_dir: Directory to save dithered images
        method: Dithering method to use
        matrix_size: Bayer matrix size for ordered dithering
        threshold: Threshold value for simple thresholding
        extensions: List of file extensions to process (e.g., ['.jpg', '.png'])
    """
    if extensions is None:
        extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
    
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    if not input_path.exists():
        print(f"✗ Error: Input directory does not exist: {input_dir}", file=sys.stderr)
        sys.exit(1)
    
    if not input_path.is_dir():
        print(f"✗ Error: Input path is not a directory: {input_dir}", file=sys.stderr)
        sys.exit(1)
    
    # Create output directory if it doesn't exist
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Find all image files
    image_files = []
    for ext in extensions:
        image_files.extend(input_path.glob(f'*{ext}'))
        image_files.extend(input_path.glob(f'*{ext.upper()}'))
    
    if not image_files:
        print(f"✗ No image files found in {input_dir}", file=sys.stderr)
        print(f"  Looking for extensions: {', '.join(extensions)}", file=sys.stderr)
        sys.exit(1)
    
    print(f"Found {len(image_files)} image(s) to process")
    print(f"Method: {method}")
    print(f"Output directory: {output_dir}")
    print()
    
    success_count = 0
    error_count = 0
    
    for i, img_file in enumerate(image_files, 1):
        try:
            # Generate output filename
            output_file = output_path / f"{img_file.stem}_dithered{img_file.suffix}"
            
            print(f"[{i}/{len(image_files)}] Processing: {img_file.name}")
            
            # Dither the image
            dither_image(
                str(img_file),
                str(output_file),
                method=method,
                matrix_size=matrix_size,
                threshold=threshold
            )
            
            success_count += 1
            print()
            
        except Exception as e:
            print(f"  ✗ Error processing {img_file.name}: {e}")
            error_count += 1
            print()
    
    print("=" * 60)
    print(f"Batch processing complete!")
    print(f"  Successful: {success_count}")
    print(f"  Failed: {error_count}")
    print(f"  Output directory: {output_dir}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description='Batch dither multiple images',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Dither all images in 'photos' directory
  %(prog)s photos/ output/
  
  # Use Atkinson dithering
  %(prog)s photos/ output/ -m atkinson
  
  # Process only JPG files
  %(prog)s photos/ output/ --extensions .jpg .jpeg
        '''
    )
    
    parser.add_argument('input_dir', type=str, help='Input directory containing images')
    parser.add_argument('output_dir', type=str, help='Output directory for dithered images')
    parser.add_argument('-m', '--method', type=str,
                       choices=['floyd-steinberg', 'atkinson', 'ordered', 'random', 'threshold'],
                       default='floyd-steinberg',
                       help='Dithering method (default: floyd-steinberg)')
    parser.add_argument('--matrix-size', type=int, choices=[2, 4, 8], default=8,
                       help='Bayer matrix size for ordered dithering (default: 8)')
    parser.add_argument('--threshold', type=int, default=127,
                       help='Threshold value for simple thresholding, 0-255 (default: 127)')
    parser.add_argument('--extensions', type=str, nargs='+',
                       help='File extensions to process (default: .jpg .jpeg .png .bmp .tiff .webp)')
    
    args = parser.parse_args()
    
    batch_dither(
        args.input_dir,
        args.output_dir,
        args.method,
        args.matrix_size,
        args.threshold,
        args.extensions
    )


if __name__ == '__main__':
    main()
