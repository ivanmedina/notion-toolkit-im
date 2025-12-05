import requests
import json
import os
from typing import Dict, List, Any


class NotionExporter:
    def __init__(self, api_key: str):
        """
        Initializes the Notion exporter
        
        Args:
            api_key: Your Notion integration token
        """
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }
        self.base_url = "https://api.notion.com/v1"
    
    def get_page(self, page_id: str) -> Dict:
        """Gets information from a page"""
        url = f"{self.base_url}/pages/{page_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_blocks(self, block_id: str) -> List[Dict]:
        """Gets all blocks from a page or block"""
        url = f"{self.base_url}/blocks/{block_id}/children"
        all_blocks = []
        has_more = True
        start_cursor = None
        
        while has_more:
            params = {}
            if start_cursor:
                params["start_cursor"] = start_cursor
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            all_blocks.extend(data.get("results", []))
            has_more = data.get("has_more", False)
            start_cursor = data.get("next_cursor")
        
        return all_blocks
    
    def get_block_content(self, block: Dict) -> str:
        """Extracts text content from a block"""
        block_type = block.get("type")
        content = block.get(block_type, {})
        
        # Extract text from rich_text
        if "rich_text" in content:
            return "".join([text.get("plain_text", "") for text in content["rich_text"]])
        
        # For code blocks
        if block_type == "code":
            code_text = "".join([text.get("plain_text", "") for text in content.get("rich_text", [])])
            language = content.get("language", "plain")
            return f"```{language}\n{code_text}\n```"
        
        return ""
    
    def export_page_recursive(self, page_id: str, output_dir: str = "notion_export", depth: int = 0) -> Dict:
        """
        Exports a page and all its subpages recursively
        
        Args:
            page_id: ID of the page to export
            output_dir: Directory where to save the files
            depth: Current depth (for tracking)
        
        Returns:
            Dictionary with the exported structure
        """
        print("  " * depth + f"📄 Exporting page: {page_id}")
        
        # Create directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Get page information
        page_info = self.get_page(page_id)
        
        # Extract title
        title_prop = page_info.get("properties", {}).get("title", {})
        if title_prop.get("type") == "title":
            title = "".join([t.get("plain_text", "") for t in title_prop.get("title", [])])
        else:
            title = "Untitled"
        
        if not title:
            title = "Untitled"
        
        # Clean title for filename
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        if not safe_title:
            safe_title = page_id
        
        # Get content blocks
        blocks = self.get_blocks(page_id)
        
        # Page data structure
        page_data = {
            "id": page_id,
            "title": title,
            "created_time": page_info.get("created_time"),
            "last_edited_time": page_info.get("last_edited_time"),
            "content": [],
            "child_pages": []
        }
        
        # Process each block
        for block in blocks:
            block_type = block.get("type")
            block_data = {
                "type": block_type,
                "id": block.get("id"),
                "content": self.get_block_content(block)
            }
            
            # If the block has children (like toggle, column, etc.)
            if block.get("has_children"):
                child_blocks = self.get_blocks(block["id"])
                block_data["children"] = [
                    {
                        "type": cb.get("type"),
                        "content": self.get_block_content(cb)
                    }
                    for cb in child_blocks
                ]
            
            # If it's a nested page
            if block_type == "child_page":
                child_page_id = block["id"]
                child_dir = os.path.join(output_dir, safe_title)
                
                # Export recursively
                child_data = self.export_page_recursive(child_page_id, child_dir, depth + 1)
                page_data["child_pages"].append(child_data)
            
            page_data["content"].append(block_data)
        
        # Save as JSON
        json_path = os.path.join(output_dir, f"{safe_title}.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(page_data, f, indent=2, ensure_ascii=False)
        
        # Save as Markdown
        md_path = os.path.join(output_dir, f"{safe_title}.md")
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(f"# {title}\n\n")
            f.write(f"**Created:** {page_info.get('created_time')}\n")
            f.write(f"**Last edited:** {page_info.get('last_edited_time')}\n\n")
            f.write("---\n\n")
            
            for block in page_data["content"]:
                if block["type"] == "child_page":
                    continue
                
                content = block.get("content", "")
                if content:
                    if block["type"] == "heading_1":
                        f.write(f"# {content}\n\n")
                    elif block["type"] == "heading_2":
                        f.write(f"## {content}\n\n")
                    elif block["type"] == "heading_3":
                        f.write(f"### {content}\n\n")
                    elif block["type"] == "bulleted_list_item":
                        f.write(f"- {content}\n")
                    elif block["type"] == "numbered_list_item":
                        f.write(f"1. {content}\n")
                    else:
                        f.write(f"{content}\n\n")
            
            # Add links to child pages
            if page_data["child_pages"]:
                f.write("\n---\n\n## Nested pages\n\n")
                for child in page_data["child_pages"]:
                    f.write(f"- [{child['title']}](./{safe_title}/{child['title']}.md)\n")
        
        print("  " * depth + f"✅ Saved: {safe_title}")
        return page_data


    def verify_connection(self) -> bool:
        """
        Verifies that the connection with Notion API works correctly
        
        Returns:
            True if the connection is successful, False otherwise
        """
        try:
            # Try to make a simple search to verify the token
            url = f"{self.base_url}/search"
            response = requests.post(
                url, 
                headers=self.headers,
                json={"page_size": 1}
            )
            response.raise_for_status()
            
            print("✅ Successful connection to Notion API")
            print(f"📊 Valid and working token")
            return True
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                print("❌ Error: Invalid or expired API token")
            elif e.response.status_code == 403:
                print("❌ Error: Insufficient permissions")
            else:
                print(f"❌ HTTP Error: {e.response.status_code}")
            return False
            
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False