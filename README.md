# ME Composite Research - Paper Alert System

A free, automated academic paper alert system for tracking the latest research in **Magnetoelectric (ME) Composite Sensors** field.

## Overview

This system automatically retrieves and monitors the latest research papers from arXiv and major academic journals in the magnetoelectric composite sensor field. It generates beautiful HTML and Markdown reports with paper titles, authors, abstracts, and direct links.

### Key Features

- **Dual Data Sources**: Retrieves papers from both arXiv (preprints) and Crossref (published journal articles)
- **Targeted Journals**: Pre-configured to monitor 5 core journals in the field
- **Smart Keyword Filtering**: Uses domain-specific keywords to ensure high relevance
- **Automated Reports**: Generates both HTML and Markdown format reports
- **Zero Dependencies**: Uses only Python standard libraries
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Highly Customizable**: Easy to modify keywords, journals, and time ranges

### Monitored Journals

| Journal | ISSN | Impact Factor |
|---------|------|---------------|
| Sensors and Actuators A: Physical | 0924-4247 | 4.9 |
| Sensors and Actuators B: Chemical | 0925-4005 | 8.4 |
| Smart Materials and Structures | 0964-1726 | 4.1 |
| IEEE Sensors Journal | 1530-437X | 4.3 |
| IEEE Transactions on Magnetics | 0018-9464 | 2.1 |

## Requirements

- **Python**: 3.6 or higher
- **Internet Connection**: Required for API access
- **No External Dependencies**: Uses only Python standard libraries

## Quick Start

### Installation

1. Clone this repository:
```bash
git clone https://github.com/YOUR_USERNAME/me-composite-research.git
cd me-composite-research
```

2. Run the script:
```bash
python me_sensor_paper_alert.py
```

The system will retrieve papers from the past 7 days and generate reports in the current directory.

### Usage Examples

**Retrieve papers from the past 14 days:**
```bash
python me_sensor_paper_alert.py --days 14
```

**Generate only HTML report:**
```bash
python me_sensor_paper_alert.py --format html
```

**Generate only Markdown report:**
```bash
python me_sensor_paper_alert.py --format markdown
```

**Combine options:**
```bash
python me_sensor_paper_alert.py --days 30 --format html
```

**View help:**
```bash
python me_sensor_paper_alert.py --help
```

## Automated Scheduling

### Windows

Use the provided batch script:
```batch
run_alert.bat
```

Or set up Windows Task Scheduler:
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to "Weekly"
4. Action: Start a program
5. Program: `python`
6. Arguments: `C:\path\to\me_sensor_paper_alert.py --days 7`

### macOS/Linux

Use the provided shell script:
```bash
chmod +x run_alert.sh
./run_alert.sh
```

Or set up a cron job:
```bash
crontab -e
```

Add this line to run every Monday at 9 AM:
```cron
0 9 * * 1 /usr/bin/python3 /path/to/me_sensor_paper_alert.py --days 7
```

## Customization

### Modify Target Journals

Edit the `target_journals` dictionary in the script (lines 37-43):

```python
self.target_journals = {
    "0924-4247": "Sensors and Actuators A: Physical",
    "0925-4005": "Sensors and Actuators B: Chemical",
    # Add more journals here
}
```

Find journal ISSNs at [Crossref](https://www.crossref.org/).

### Modify Keywords

Edit the `keywords` list in the script (lines 46-52):

```python
self.keywords = [
    "magnetoelectric sensor",
    "magnetoelectric composite",
    "multiferroic sensor",
    # Add more keywords here
]
```

### Configure Email for Better Performance

Edit line 34 to use Crossref's "polite pool":

```python
self.mailto = "your-email@example.com"
```

This provides faster response times and higher rate limits.

## How It Works

### Data Retrieval

**arXiv API**: The system queries arXiv for preprints using domain-specific keywords. Results are filtered by submission date to include only recent papers.

**Crossref API**: The system queries each target journal for recently published papers. Results are filtered using core keywords (magnetoelectric, multiferroic, magnetostrictive) to ensure relevance.

### Keyword Matching

For Crossref results, the system uses a two-tier keyword strategy:

**Core Keywords** (must match at least one):
- magnetoelectric
- multiferroic
- magnetostrictive
- me composite

**Application Keywords** (enhance relevance):
- sensor
- magnetic field
- detection
- sensing

### Report Generation

The system generates two types of reports:

**HTML Report**: Modern, responsive design with gradient headers, statistics cards, and paper cards. Includes clickable DOI links and keyword tags.

**Markdown Report**: Plain text format for easy archiving and version control.

## API Rate Limits

**arXiv API**: The system includes a 3-second delay between requests as recommended by arXiv.

**Crossref API**: The system includes a 2-second delay between requests. Configuring your email address provides access to the "polite pool" with better performance.

## Example Output

After running the script, you'll get two files:
- `paper_alert_YYYYMMDD_HHMMSS.html` - HTML report
- `paper_alert_YYYYMMDD_HHMMSS.md` - Markdown report

Open the HTML file in your browser to view a beautifully formatted report with:
- Total paper count statistics
- Separate sections for arXiv preprints and journal articles
- Complete metadata for each paper (title, authors, abstract, links)
- Matched keyword tags
- Clickable links to full papers

## Troubleshooting

### No Papers Found

- Check your internet connection
- Increase the time range (e.g., `--days 14` or `--days 30`)
- Verify that the APIs are accessible

### Too Many Irrelevant Papers

- Tighten the keyword matching logic in the `search_crossref` method
- Add more specific core keywords
- Require matching multiple keywords simultaneously

### Script Errors

- Ensure Python 3.6+ is installed: `python --version`
- Check the error message for specific issues
- Verify API endpoints are accessible

## Contributing

Contributions are welcome! Possible improvements include:

- Adding more data sources (PubMed, Web of Science, etc.)
- Implementing email notifications
- Adding paper deduplication
- Developing a web interface
- Integrating ML models for paper classification

## License

This project is released under the MIT License. Feel free to use, modify, and distribute.

## Acknowledgments

This system uses the following free API services:

- [arXiv API](https://info.arxiv.org/help/api/index.html) - Cornell University's preprint database
- [Crossref API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) - Scholarly metadata service

## Citation

If you use this tool in your research, please cite:

```bibtex
@software{me_composite_alert,
  title = {ME Composite Research Paper Alert System},
  author = {Manus AI},
  year = {2025},
  url = {https://github.com/YOUR_USERNAME/me-composite-research}
}
```

---

**Version**: 1.0  
**Last Updated**: 2025-12-30  
**Maintainer**: Manus AI
