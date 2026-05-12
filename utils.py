import requests
from PIL import Image
from io import BytesIO


# -----------------------------
# IMAGE QUALITY CHECK
# -----------------------------

def validate_image(image_url):

    try:

        response = requests.get(image_url)

        image = Image.open(BytesIO(response.content))

        width, height = image.size

        if width < 300 or height < 300:
            return False

        return True

    except:
        return False


# -----------------------------
# CONFIDENCE CHECK
# -----------------------------

def low_confidence(confidence):

    try:

        confidence = confidence.replace("%", "")
        confidence = int(confidence)

        return confidence < 50

    except:
        return False