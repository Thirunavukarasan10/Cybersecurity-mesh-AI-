import torch

class ModelSecurity:
    def __init__(self, model):
        self.model = model

    def secure_predict(self, images):
        if not self.validate(images):
            raise Exception("Potential attack detected! Blocking input.")
        return self.model(images)

    def validate(self, images):
        return torch.isfinite(images).all()

    def verify_model_integrity(self):
        for param in self.model.parameters():
            if not torch.isfinite(param).all():
                return False
        return True
