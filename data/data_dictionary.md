# Data Dictionary

| Column | Type | Format | Example | Description |
|---|---|---|---|---|
| event_id | text | unique ID | E001 | Unique ID of each log event |
| timestamp | datetime | YYYY-MM-DD HH:MM:SS | 2026-03-02 08:00:00 | When the event happened |
| username | text | any non-empty text | ali | Account that triggered the event |
| source_ip | text | valid IPv4/IPv6 address | 10.0.0.11 | Address the event came from |
| event_type | text | login, logout, role_change | login | Kind of event |
| status | text | success, failure, admin_granted, standard_granted | success | Result of the event |