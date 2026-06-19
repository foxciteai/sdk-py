# Foxcite Python SDK

The official Python client library for the Foxcite API. Exposes fully typed Pydantic v2 schemas and supports both synchronous and asynchronous usage.

## Installation

```bash
pip install foxcite-sdk
```

## Quick Start

```python
from foxcite import Foxcite

client = Foxcite(api_key="seomd_live_...")

# List brand workspaces
brands = client.brands.list()
print("Brands:", [b.name for b in brands])

# Execute a quick audit
audit = client.audits.quick_audit(
    name="My Brand",
    domain="mybrand.com",
    niche="SaaS Analytics",
    query="best saas analytics tools"
)
print("Quick Audit Scan ID:", audit.scan_id)
```
