import pytest
from decimal import Decimal
from handler import execute_action, handle_webhook

@pytest.fixture
def tenant_ctx():
    return {"tenant_id": "test_org_001", "access_token": "mock_token"}

def test_reconcile_payout_variance_logic(tenant_ctx):
    """Test 1: Verify exact numeric invariants for reconciliation."""
    payload = {
        "transaction_id": "1234567890",
        "expected_net_amount": 98.5,
        "actual_received_amount": 97.2
    }
    result = execute_action("reconcile_payout_variance", payload, tenant_ctx)
    
    assert result["transaction_id"] == "1234567890"
    assert result["status"] == "DISCREPANCY_DETECTED"
    assert result["variance"] == pytest.approx(-1.3)
    assert "timestamp" in result

def test_calculate_effective_fee_rate_edge_cases(tenant_ctx):
    """Test 2: Verify fee calculation logic for different cycles and types."""
    # PIX D0: (0.0099 + 0.0250) * 100 = 3.49
    payload_pix = {"gross_amount": 100, "is_pix_transaction": True, "cycle": "D0"}
    res_pix = execute_action("calculate_effective_fee_rate", payload_pix, tenant_ctx)
    assert res_pix["fee"] == 3.49
    assert res_pix["net"] == 96.51

    # Credit D30: (0.0399 + 0.0000) * 100 = 3.99
    payload_cc = {"gross_amount": 100, "is_pix_transaction": False, "cycle": "D30"}
    res_cc = execute_action("calculate_effective_fee_rate", payload_cc, tenant_ctx)
    assert res_cc["fee"] == 3.99
    assert res_cc["net"] == 96.01

def test_handle_webhook_flow(tenant_ctx):
    """Test 3: Verify webhook classification and handling."""
    webhook_payload = {
        "data": {"id": "evt_999"},
        "transaction_amount": 500.0
    }
    result = handle_webhook("payment.created", webhook_payload, tenant_ctx)
    
    assert result["handled"] is True
    assert result["event_type"] == "payment.created"
    assert result["data"]["transaction_id"] == "evt_999"
    assert result["data"]["status"] == "MATCHED"

def test_boundary_and_invalid_inputs(tenant_ctx):
    """Test 4: Verify resilience against zero values and unknown actions."""
    # Zero values
    zero_payload = {"gross_amount": 0, "is_pix_transaction": False, "cycle": "D30"}
    res_zero = execute_action("calculate_effective_fee_rate", zero_payload, tenant_ctx)
    assert res_zero["fee"] == 0.0
    assert res_zero["net"] == 0.0

    # Flag unmatched
    res_flag = execute_action("flag_unmatched_settlement_ids", {}, tenant_ctx)
    assert res_flag["flagged"] is True
    assert res_flag["severity"] == "HIGH"

    # Unknown action
    with pytest.raises(ValueError, match="Unknown action"):
        execute_action("invalid_action", {}, tenant_ctx)

def test_webhook_failed_event(tenant_ctx):
    """Verify payment.failed webhook logic."""
    result = handle_webhook("payment.failed", {}, tenant_ctx)
    assert result["handled"] is True
    assert result["data"]["action"] == "dunning_trigger"
    assert result["data"]["status"] == "PIX_FALLBACK_READY"

def test_reconciliation_precision(tenant_ctx):
    """Verify floating point precision handling."""
    payload = {
        "transaction_id": "prec_001",
        "expected_net_amount": 100.005,
        "actual_received_amount": 100.006
    }
    # 100.01 - 100.01 = 0.00 (MATCHED)
    result = execute_action("reconcile_payout_variance", payload, tenant_ctx)
    assert result["status"] == "MATCHED"