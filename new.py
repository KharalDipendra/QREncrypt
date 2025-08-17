import qrcode
from PIL import Image
import hashlib
import random
import sys

def get_module_positions(n_modules, key, flip_ratio=0.1):
    """Generate pseudo-random module positions to flip based on the key."""
    random.seed(int(hashlib.sha256(key.encode()).hexdigest(), 16))
    total = n_modules * n_modules
    num_to_flip = int(total * flip_ratio)
    positions = set()
    while len(positions) < num_to_flip:
        x = random.randint(0, n_modules-1)
        y = random.randint(0, n_modules-1)
        positions.add((x, y))
    return list(positions)

def scramble_qr(input_data_or_image, key, output_filename="scrambled_qr.png", flip_ratio=0.1):
    """
    - If input_data_or_image is a string → generates a QR code and scrambles it.
    - If input_data_or_image is an Image → scrambles (or unscrambles) the image.
    Running twice with the same key restores the original QR.
    """

    if isinstance(input_data_or_image, str):
        qr = qrcode.QRCode(
            version=None,  # automatic sizing
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4
        )
        qr.add_data(input_data_or_image)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
        n_modules = qr.modules_count
        box_size = qr.box_size
    elif isinstance(input_data_or_image, Image.Image):
        img = input_data_or_image.convert("RGB")
        box_size = 10
        n_modules = (img.size[0] - 2*box_size*4) // box_size
    else:
        raise ValueError("Input must be a string or PIL.Image.Image")

    pixels = img.load()
    positions = get_module_positions(n_modules, key, flip_ratio)

    # Flip whole modules
    for mx, my in positions:
        for i in range(box_size):
            for j in range(box_size):
                x = mx*box_size + i
                y = my*box_size + j
                r, g, b = pixels[x, y]
                pixels[x, y] = (255-r, 255-g, 255-b)

    img.save(output_filename)
    print(f"QR saved as {output_filename}")
    return img


scrambled_img = scramble_qr("The highest bidding price is 406714 NZ$", "group1222", "scrambled_qr.png")


scramble_qr(scrambled_img, "group1222", "restored_qr.png")
