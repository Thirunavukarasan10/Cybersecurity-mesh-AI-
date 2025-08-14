import torch
import torch.nn as nn
import torch.optim as optim
import torchvision
import torchvision.transforms as transforms
from model import SimpleCNN
from secure_layer import ModelSecurity

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# 🔹 Initialize Model with Security
model = SimpleCNN().to(device)
secure_trainer = ModelSecurity(model)

# 🔹 Train Model
def train_model(epochs=10):
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))
    ])
    
    trainset = torchvision.datasets.CIFAR10(root='./data', train=True, download=True, transform=transform)
    trainloader = torch.utils.data.DataLoader(trainset, batch_size=32, shuffle=True)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.SGD(model.parameters(), lr=0.001, momentum=0.9)

    for epoch in range(epochs):
        running_loss = 0.0
        
        for images, labels in trainloader:
            images, labels = images.to(device), labels.to(device)
            
            # Validate Data
            if not secure_trainer.validate(images):
                continue
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item()
        
        print(f"Epoch {epoch+1}, Loss: {running_loss:.4f}")
        
        # Verify Model Integrity
        if not secure_trainer.verify_model_integrity():
            raise Exception("Model compromised during training!")

    # Save Model
    torch.save(model.state_dict(), "model.pth")

if __name__ == "__main__":
    train_model()