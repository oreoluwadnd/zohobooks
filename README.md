# Zoho Books Invoice Scraper

Web scraper for collecting paid invoices from Zoho Books Demo Company.

## Requirements

- Python 3.9+
- Google Chrome browser
- Poetry for dependency management

## How to Run

**First time setup:**
```bash
poetry install
```

**Then run the scraper:**
```bash
./run.sh
# OR
poetry run python src/main.py
```

## Output

CSV files are saved to `output/` with these columns:
- `invoice_id`: Invoice identifier
- `customer`: Customer name
- `amount`: Invoice amount
- `paid_at`: Payment date
- `status`: Payment status (Paid/Partially Paid)

## Configuration

Edit `.env` to customize:
- `HEADLESS`: Set to `true` for headless mode
- `WAIT_TIMEOUT`: Timeout in seconds (default: 30)
- `LOG_LEVEL`: Logging level (INFO, DEBUG, etc.)

**Runtime:** ~2-3 minutes

## Troubleshooting

- **Permission denied:** Run `chmod +x run.sh`
- **Import errors:** Run `poetry install`
- **Chrome not found:** Install Google Chrome