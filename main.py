import torch
import torchvision
import torchvision.transforms as transforms

import matplotlib.pyplot as plt
import numpy as np
from model import SimpleCNN
from secure_layer import ModelSecurity

# 🔹 CIFAR-10 Classes
classes = ['plane', 'car', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', 'truck']

# 🔹 Set Device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# 🔹 Load Model with Security Wrapper
model = SimpleCNN().to(device)
model.load_state_dict(torch.load("model.pth", map_location=device))
model.eval()

# Initialize security layer
secure_model = ModelSecurity(model)

# 🔹 Load Test Dataset with additional security checks
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))  # Standard CIFAR-10 normalization
])


testset = torchvision.datasets.CIFAR10(root='./data', train=False, download=True, transform=transform)
testloader = torch.utils.data.DataLoader(testset, batch_size=1, shuffle=True)

# 🔹 Detection Function
def detect_objects():
    dataiter = iter(testloader)
    images, labels = next(dataiter)
    
    try:
        images, labels = images.to(device), labels.to(device)
        outputs = secure_model.secure_predict(images)
        _, predicted = torch.max(outputs, 1)
        
        prediction = classes[predicted.item()]
        print(f"✅ Secure Prediction: {prediction}")
        
        # Show image with security indicator
        show_image_with_prediction(images.cpu().squeeze(), prediction, secure=True)
        
    except Exception as e:
        print(f"🚨 Security Alert: {str(e)}")
        show_image_with_prediction(images.cpu().squeeze(), "BLOCKED", secure=False)

# 🔹 Image Visualization Function
# 🔹 Improved Image Visualization Function


# 🔹 Correct Image Display Function
def show_image_with_prediction(img_tensor, prediction, secure=True):
    # Move to CPU and convert tensor to numpy
    img = img_tensor.squeeze(0).cpu().numpy().transpose((1, 2, 0))  # CxHxW → HxWxC
    
    # 🔸 Correct Unnormalization
    mean = np.array([0.5, 0.5, 0.5])
    std = np.array([0.5, 0.5, 0.5])
    img = (img * std) + mean  # Reverse normalization
    img = np.clip(img, 0, 1)  # Keep values between 0-1

    # 🔸 Display the Image
    plt.figure(figsize=(5, 5))  # Make the image larger and clearer
    plt.imshow(img)
    
    # Set text color
    color = "green" if secure else "red"
    bbox_color = "lime" if secure else "pink"
    
    # 🔸 Add Prediction Label
    plt.text(5, 5, f"{prediction}", fontsize=16, color=color,
             bbox=dict(facecolor=bbox_color, alpha=0.8))
    
    status = "SECURE" if secure else "BLOCKED"
    plt.title(f"Status: {status}", color=color, fontsize=14)
    plt.axis('off')
    plt.show()



if __name__ == "__main__":
    detect_objects()
