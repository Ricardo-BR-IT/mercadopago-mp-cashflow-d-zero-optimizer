# MP-Cashflow-D-Zero-Optimizer (MERCADOPAGO)

Automates the reconciliation of net settlement amounts by calculating the exact fee variance between D+0, D+14, and D+30 liberation cycles, identifying discrepancies between expected PIX/Credit net payouts and actual bank deposits.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/mercadopago/mercadopago-mp-cashflow-d-zero-optimizer
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/mercadopago/mercadopago-mp-cashflow-d-zero-optimizer/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/mercadopago/mercadopago-mp-cashflow-d-zero-optimizer`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/mercadopago-mp-cashflow-d-zero-optimizer/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
