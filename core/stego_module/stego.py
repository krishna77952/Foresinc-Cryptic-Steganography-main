import stepic
from PIL import Image

def hide_text_in_image(image_path, text, output_path):
    img = Image.open(image_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    stego_img = stepic.encode(img, text.encode())
    # Always save as PNG for lossless output
    stego_img.save(output_path, format='PNG')

def reveal_text_from_image(image_path):
    img = Image.open(image_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    return stepic.decode(img)

