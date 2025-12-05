# Notion Toolkit IM

A Python toolkit for working with the Notion API. Currently supports recursive page export to JSON and Markdown formats.

## Features

✅ **Recursive export** - Automatically downloads all nested pages  
✅ **Dual format** - Saves in both JSON (complete structure) and Markdown (readable format)  
✅ **Preserves hierarchy** - Maintains folder structure matching your Notion organization  
✅ **Handles pagination** - Downloads pages with many blocks automatically  
✅ **Multiple block types** - Supports headings, lists, code blocks, text, and more  
✅ **Library & CLI** - Use as a Python library or standalone CLI tool

## Installation

### As a Library

```bash
# From local path (development)
pip install -e /path/to/notion-toolkit-im

# From GitHub
pip install git+https://github.com/ivanmedina/notion-toolkit-im.git
```

### For CLI Usage

1. Clone the repository:
```bash
git clone https://github.com/ivanmedina/notion-toolkit-im.git
cd notion-toolkit-im
```

2. Install dependencies:
```bash
pip install requests python-dotenv
```

## Setup

### 1. Create a Notion Integration

1. Go to https://www.notion.so/my-integrations
2. Click **"+ New integration"**
3. Give it a name (e.g., "Page Exporter")
4. Select the workspace you want to use
5. Under **Capabilities**, set:
   - Content Capabilities: **Read content**
   - User Capabilities: **No user information** (sufficient for exports)
6. Click **Submit**
7. Copy the **Internal Integration Token** (starts with `secret_`)

### 2. Share Pages with Your Integration

1. Open the Notion page you want to export
2. Click the three dots **⋯** in the top right
3. Scroll down and click **"Connections"** or **"Add connections"**
4. Find and select your integration
5. Click **Confirm**

⚠️ **Important:** The integration can only access pages that have been explicitly shared with it.

### 3. Get Your Page ID

The page ID is found in the URL of your Notion page:

```
https://www.notion.so/My-Page-abc123def456789
                              └─────────────┘
                                 Page ID
```

The ID is the string after the last dash (`-`) or the entire string after the last `/` if there's no dash.

## Usage

### Option 1: Using the CLI (main.py)

#### Setup Environment

Create a `.env` file in the project root:
```bash
NOTION_API_KEY=secret_your_token_here
```

#### Run the Export

```bash
python main.py <PAGE_ID>
```

**Example:**
```bash
python main.py abc123def456789
```

The exported files will be saved in the `notion_export/` directory.

#### Verify Connection (Optional)

To test your API connection before exporting, uncomment this line in `main.py`:
```python
exporter.verify_connection()
```

### Option 2: Using as a Python Library

```python
from notion_toolkit_im import NotionExporter

# Initialize the exporter
api_key = "secret_your_token_here"
exporter = NotionExporter(api_key)

# Verify connection (optional)
if exporter.verify_connection():
    print("Connection successful!")

# Export a page and all its children
page_id = "abc123def456789"
result = exporter.export_page_recursive(
    page_id=page_id,
    output_dir="my_export",  # Optional, defaults to "notion_export"
    depth=0                   # Optional, for internal tracking
)

# Access export results
print(f"Exported: {result['title']}")
print(f"Total child pages: {len(result['child_pages'])}")
```

#### Advanced Library Usage

```python
from notion_toolkit_im import NotionExporter

exporter = NotionExporter("secret_your_token")

# Get page information
page_info = exporter.get_page("page_id_here")
print(page_info['properties'])

# Get all blocks from a page
blocks = exporter.get_blocks("page_id_here")
for block in blocks:
    print(f"{block['type']}: {exporter.get_block_content(block)}")

# Export with custom settings
result = exporter.export_page_recursive(
    page_id="your_page_id",
    output_dir="custom_folder"
)
```

## Output Structure

The script creates a folder structure like this:

```
notion_export/
├── My Main Page.json
├── My Main Page.md
└── My Main Page/
    ├── Subpage 1.json
    ├── Subpage 1.md
    └── Subpage 1/
        ├── Nested Page.json
        └── Nested Page.md
```

### File Formats

- **JSON files** - Complete page structure with all metadata and block information
- **Markdown files** - Human-readable format with formatted content and links to child pages

## Supported Block Types

- Paragraphs
- Headings (H1, H2, H3)
- Bulleted lists
- Numbered lists
- Code blocks (with syntax highlighting markers)
- Toggle blocks (with children)
- Child pages (exported recursively)

## API Methods

### `NotionExporter(api_key: str)`
Initialize the exporter with your Notion API key.

### `verify_connection() -> bool`
Verify that the API connection works correctly.

**Returns:** `True` if connection is successful, `False` otherwise.

### `get_page(page_id: str) -> Dict`
Get information from a specific page.

**Returns:** Dictionary with page properties and metadata.

### `get_blocks(block_id: str) -> List[Dict]`
Get all blocks from a page or block. Handles pagination automatically.

**Returns:** List of block dictionaries.

### `get_block_content(block: Dict) -> str`
Extract text content from a block.

**Returns:** String with the block's text content.

### `export_page_recursive(page_id: str, output_dir: str = "notion_export", depth: int = 0) -> Dict`
Export a page and all its subpages recursively.

**Parameters:**
- `page_id`: ID of the page to export
- `output_dir`: Directory where files will be saved (default: "notion_export")
- `depth`: Current recursion depth (used internally for tracking)

**Returns:** Dictionary with the complete exported structure.

## Troubleshooting

### "Invalid or expired API token"
- Double-check your integration token
- Make sure you copied the complete token (starts with `secret_`)

### "Insufficient permissions"
- Ensure you've shared the page with your integration
- Check that your integration has "Read content" capability

### "Page not found"
- Verify the page ID is correct
- Confirm the page has been shared with your integration
- Make sure the page exists and hasn't been deleted

### Rate Limits
The Notion API has rate limits (3 requests per second). The script handles this automatically by processing pages sequentially.

### "NOTION_API_KEY environment variable not set"
- Make sure you created the `.env` file
- Verify the `.env` file is in the same directory as `main.py`
- Check that `python-dotenv` is installed: `pip install python-dotenv`

## API Limits (Free Tier)

Notion's free API tier includes:
- Rate limit: 3 requests per second
- No cost for API usage
- Full access to read operations

## Project Structure

```
notion-toolkit-im/
├── notion_toolkit_im/
│   ├── __init__.py          # Package exports
│   └── exporter.py          # NotionExporter class
├── main.py                   # CLI interface
├── .env                      # Environment variables (create this)
├── .env.example              # Example environment file
├── README.md                 # This file
└── LICENSE.txt               # License information
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `NOTION_API_KEY` | Yes | Your Notion integration token |

## Dependencies

- `requests` - HTTP library for API calls
- `python-dotenv` - Environment variable management (CLI only)

## Contributing

Found a bug or want to add a feature? Feel free to submit issues or pull requests!

## License

MIT License - Feel free to use and modify as needed.

## Future Features

- [ ] Image export support
- [ ] Database export
- [ ] Page upload functionality
- [ ] Sync capabilities
- [ ] Custom export formats

## Notes

- The script does not currently export images, files, or databases
- Block formatting may vary slightly from the original Notion appearance
- Large workspaces may take several minutes to export completely