from backend.schemas import WalletConnect
from pydantic import ValidationError
import pytest

def test_dummy_only():
    with pytest.raises(ValidationError): WalletConnect(demo_wallet_code='real-key')
    assert WalletConnect(demo_wallet_code='DEMO-123').demo_wallet_code=='DEMO-123'
