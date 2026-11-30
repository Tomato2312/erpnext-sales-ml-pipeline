# ERPNext development environment

ERPNext is deliberately kept outside this repository's Compose file because a correct Frappe stack includes its own services, images, migrations, and site lifecycle.

Use the maintained `frappe_docker` project to create a local development site, then configure this repository's `.env` with the resulting base URL and a dedicated API user's key and secret.

Minimum DocTypes required by this project:

- Customer
- Item and Item Group
- Sales Invoice and Sales Invoice Item
- Warehouse
- Stock Ledger Entry

Create and test custom prediction fields only after the feature and model contracts are stable. Keep the API user read-only until the reverse-ETL milestone.
