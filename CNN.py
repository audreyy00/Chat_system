import base64
from io import BytesIO
from PIL import Image
from ultralytics import YOLO

class Recognizer:
    def __init__(self, model):
        self.model = YOLO(model)  # deploy YOLO model
        self.max_image_size = 10 * 1024 * 1024  # 10MB limit of image size

    def recognize(self, img_str):
        if len(img_str) > self.max_image_size:
            return "Upload image over the limit size "
        try:
            img_data = base64.b64decode(img_str)
            img = Image.open(BytesIO(img_data)).convert("RGB")
            results = self.model(img)
            detections = []

            for result in results:
                for box in result.boxes:
                    detections.append({
                        "name": result.names[int(box.cls)],
                        "confidence": float(box.conf)
                    })

            if len(detections) == 0:
                reply = "No objects detected."
            else:
                reply = "The following objects were detected：\n" + "\n".join(
                    f"{obj['name']} ({obj['confidence']:.2f})"
                    for obj in detections
                )

            return reply

        except Exception as e:
            return f"Image processing failed: {str(e)}"