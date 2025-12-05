import os
import sys
from dotenv import load_dotenv
from notion_toolkit_im import NotionExporter

# Load environment variables from .env file
load_dotenv()

# Example usage
if __name__ == "__main__":
    # Get API key from environment variable
    API_KEY = os.getenv("NOTION_API_KEY", "")
    
    if not API_KEY:
        print("❌ Error: NOTION_API_KEY environment variable not set")
        exit(1)
    
    # Get Page ID from command line argument
    if len(sys.argv) < 2:
        print("❌ Error: Page ID not provided")
        print("Usage: python main.py <PAGE_ID>")
        exit(1)
    
    PAGE_ID = sys.argv[1]
    
    # Create exporter
    exporter = NotionExporter(API_KEY)
    # exporter.verify_connection()
    
    try:
        print("🚀 Starting export...\n")
        result = exporter.export_page_recursive(PAGE_ID, "notion_export")
        print(f"\n✨ Export completed!")
        print(f"📁 Files saved in: notion_export/")
        print(f"📊 Total child pages: {len(result['child_pages'])}")
    except Exception as e:
        print(f"\n❌ Error: {e}")