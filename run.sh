#!/bin/bash
# Quick run script for the Zoho Books Invoice Scraper

echo "🚀 Starting Zoho Books Invoice Scraper..."
echo "⏰ Start time: $(date)"
echo ""

# Run the scraper
poetry run python src/main.py

EXIT_CODE=$?

echo ""
echo "⏰ End time: $(date)"

if [ $EXIT_CODE -eq 0 ]; then
    echo "✅ Scraping completed successfully!"
    echo "📁 Check the output/ directory for CSV files!"
else
    echo "❌ Scraping failed with exit code $EXIT_CODE"
    exit $EXIT_CODE
fi
