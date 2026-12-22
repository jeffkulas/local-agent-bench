# Customer exports

- a.csv comes from the CRM: updated_at is ISO 8601 with a UTC offset (2026-10-03T14:05:00+02:00).
- b.csv comes from the shop: updated_at is Unix time in seconds (UTC).
- Both have the columns email, name, phone, updated_at. Empty fields are empty strings.
