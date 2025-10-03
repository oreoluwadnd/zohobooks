# Zoho Books Invoice Scraper

Web scraper for collecting paid invoices from Zoho Books Demo Company.

## Requirements

### Option 1: Docker (Recommended)
- Docker
- Docker Compose

### Option 2: Local Installation
- Python 3.9+
- Poetry for dependency management

## How to Run

### Using Docker (Recommended)

**Build and run with Docker Compose:**
```bash
docker-compose up --build
```

**Or using Docker directly:**
```bash
# Build the image
docker build -t zoho-scraper .

# Run the container
docker run --rm \
  -v $(pwd)/output:/app/output \
  -v $(pwd)/logs:/app/logs \
  zoho-scraper
```

### Using Local Python Installation

**First time setup:**
```bash
poetry install
playwright install chromium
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

Create a `.env` file (or copy from `.env.example`):
```bash
cp .env.example .env
```

Available options:
- `HEADLESS`: Set to `true` for headless mode (default: true in Docker)
- `WAIT_TIMEOUT`: Timeout in seconds (default: 30)
- `LOG_LEVEL`: Logging level (INFO, DEBUG, etc.)

**Runtime:** ~2-3 minutes

## Docker Environment Variables

You can override environment variables in `docker-compose.yml` or pass them at runtime:
```bash
docker run --rm \
  -e HEADLESS=false \
  -e LOG_LEVEL=DEBUG \
  -v $(pwd)/output:/app/output \
  -v $(pwd)/logs:/app/logs \
  zoho-scraper
```

## Troubleshooting

- **Permission denied:** Run `chmod +x run.sh`
- **Import errors:** Run `poetry install`
- **Chrome not found:** Install Google Chrome