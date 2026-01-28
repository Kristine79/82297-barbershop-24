"""
Create sample car images for testing
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os


def create_sample_car_image(filename="sample_car.jpg", width=800, height=600):
    """
    Create a simple sample car image for testing
    
    Args:
        filename: Output filename
        width: Image width
        height: Image height
    """
    # Create base image
    img = Image.new('RGB', (width, height), color=(200, 200, 200))
    draw = ImageDraw.Draw(img)
    
    # Draw car body (simplified)
    car_x = width // 4
    car_y = height // 2
    car_width = width // 2
    car_height = height // 4
    
    # Main body
    draw.rectangle(
        [car_x, car_y, car_x + car_width, car_y + car_height],
        fill=(100, 150, 200),
        outline=(50, 75, 100),
        width=3
    )
    
    # Roof
    roof_height = car_height // 2
    draw.rectangle(
        [car_x + car_width // 4, car_y - roof_height, 
         car_x + 3 * car_width // 4, car_y],
        fill=(80, 120, 180),
        outline=(50, 75, 100),
        width=3
    )
    
    # Windows
    window_margin = 10
    draw.rectangle(
        [car_x + car_width // 4 + window_margin, car_y - roof_height + window_margin,
         car_x + car_width // 2 - window_margin, car_y - window_margin],
        fill=(150, 200, 255),
        outline=(50, 75, 100),
        width=2
    )
    draw.rectangle(
        [car_x + car_width // 2 + window_margin, car_y - roof_height + window_margin,
         car_x + 3 * car_width // 4 - window_margin, car_y - window_margin],
        fill=(150, 200, 255),
        outline=(50, 75, 100),
        width=2
    )
    
    # Wheels
    wheel_radius = 30
    wheel_y = car_y + car_height - 10
    
    # Front wheel
    draw.ellipse(
        [car_x + car_width // 4 - wheel_radius, wheel_y - wheel_radius,
         car_x + car_width // 4 + wheel_radius, wheel_y + wheel_radius],
        fill=(40, 40, 40),
        outline=(20, 20, 20),
        width=3
    )
    
    # Rear wheel
    draw.ellipse(
        [car_x + 3 * car_width // 4 - wheel_radius, wheel_y - wheel_radius,
         car_x + 3 * car_width // 4 + wheel_radius, wheel_y + wheel_radius],
        fill=(40, 40, 40),
        outline=(20, 20, 20),
        width=3
    )
    
    # Add simulated damage (scratch)
    damage_x = car_x + car_width // 2
    damage_y = car_y + car_height // 3
    
    # Draw scratch lines
    for i in range(3):
        draw.line(
            [damage_x + i * 5, damage_y, damage_x + 100 + i * 5, damage_y + 30],
            fill=(255, 100, 100),
            width=3
        )
    
    # Add damage indicator circle
    draw.ellipse(
        [damage_x - 60, damage_y - 30, damage_x + 140, damage_y + 60],
        outline=(255, 0, 0),
        width=3
    )
    
    # Add text
    try:
        # Try to add text (may fail if font not available)
        draw.text(
            (width // 2 - 100, 30),
            "Sample Car - Test Image",
            fill=(50, 50, 50)
        )
        draw.text(
            (damage_x - 50, damage_y - 60),
            "Damage Area",
            fill=(255, 0, 0)
        )
    except:
        pass
    
    # Save image
    output_dir = "data/sample_images"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, filename)
    img.save(output_path, quality=95)
    
    print(f"✓ Sample image created: {output_path}")
    return output_path


def create_multiple_samples():
    """Create multiple sample images with different damage types"""
    
    samples = [
        ("sample_car_scratch.jpg", "Scratch"),
        ("sample_car_dent.jpg", "Dent"),
        ("sample_car_paint.jpg", "Paint Damage"),
    ]
    
    for filename, damage_type in samples:
        create_sample_car_image(filename)
    
    print(f"\n✓ Created {len(samples)} sample images in data/sample_images/")


if __name__ == "__main__":
    create_multiple_samples()
