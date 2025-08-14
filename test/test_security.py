import sys
import os
import pytest
import torch
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), os.path.pardir)))   
from secure_layer import ModelSecurity, SecurityException
from model import SimpleCNN
from main import testloader  # Or load test data directly

@pytest.fixture
def setup():
    model = SimpleCNN()
    secure_model = ModelSecurity(model)
    test_input, _ = next(iter(testloader))
    return secure_model, test_input

def test_model_tampering(setup):
    secure_model, test_input = setup
    # Tamper with weights
    secure_model.model.conv1.weight.data[0,0,0,0] = 999
    with pytest.raises(SecurityException):
        secure_model.secure_predict(test_input)

def test_adversarial_input(setup):
    secure_model, test_input = setup
    adversarial = test_input + 0.1*torch.randn_like(test_input)
    with pytest.raises(SecurityException):
        secure_model.secure_predict(adversarial)

def test_clean_input(setup):
    secure_model, test_input = setup
    try:
        secure_model.secure_predict(test_input)
    except SecurityException:
        pytest.fail("Blocked valid input")
