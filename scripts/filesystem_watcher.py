#!/usr/bin/env python3
"""
File System Watcher - Monitor drop folder for new files.

Monitors a specified folder for new files and creates action
files in the Needs_Action folder.

USAGE:
    # Monitor a drop folder
    python filesystem_watcher.py --watch /path/to/drop/folder

    # Run continuously
    python filesystem_watcher.py --daemon --watch /path/to/drop/folder

SETUP:
    1. Create a drop folder (e.g., ~/Dropbox/AI_Employee)
    2. Run the watcher pointing to that folder
    3. Drop files in the folder for automatic processing
"""

import os
import sys
import shutil
import time
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Import base watcher
from base_watcher import BaseWatcher, VAULT_ROOT

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
DROP_FOLDER_DEFAULT = PROJECT_ROOT / "Drop_Folder"


class DropFolderHandler(FileSystemEventHandler):
    """Handle file creation events in drop folder."""

    def __init__(self, watcher_instance):
        super().__init__()
        self.watcher = watcher_instance
        self.processed = set()

    def on_created(self, event):
        """Handle new file creation."""
        if event.is_directory:
            return

        source_path = Path(event.src_path)

        # Skip hidden files and temporary files
        if source_path.name.startswith('.') or source_path.name.startswith('~'):
            return

        # Skip if already processed
        file_hash = self._get_file_hash(source_path)
        if file_hash in self.processed:
            return

        # Create item for processing
        item = {
            'id': f"file_{file_hash[:12]}",
            'data': {
                'source_path': str(source_path),
                'filename': source_path.name,
                'size': source_path.stat().st_size,
                'modified': datetime.fromtimestamp(source_path.stat().st_mtime).isoformat(),
                'type': 'file_drop'
            }
        }

        # Process the file
        self.watcher.process_item(item)
        self.processed.add(file_hash)

    def _get_file_hash(self, filepath: Path) -> str:
        """Generate hash of file for deduplication."""
        # Use filename + size + modified time as simple hash
        stat = filepath.stat()
        content = f"{filepath.name}{stat.st_size}{stat.st_mtime}"
        return hashlib.md5(content.encode()).hexdigest()


class FileSystemWatcher(BaseWatcher):
    """Monitor file system drop folder for new files."""

    def __init__(self, watch_folder: Path = None, **kwargs):
        super().__init__(name="FileSystemWatcher", **kwargs)
        self.watch_folder = Path(watch_folder or DROP_FOLDER_DEFAULT)
        self.watch_folder.mkdir(parents=True, exist_ok=True)
        self.observer = None

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """Check drop folder for new files (polling mode)."""
        items = []

        # Get all files in drop folder
        for filepath in self.watch_folder.glob("*"):
            if filepath.is_file() and not filepath.name.startswith('.'):
                # Create item
                stat = filepath.stat()
                file_hash = hashlib.md5(
                    f"{filepath.name}{stat.st_size}{stat.st_mtime}".encode()
                ).hexdigest()

                items.append({
                    'id': f"file_{file_hash[:12]}",
                    'data': {
                        'source_path': str(filepath),
                        'filename': filepath.name,
                        'size': stat.st_size,
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        'type': 'file_drop'
                    }
                })

        return items

    def create_action_file(self, item: Dict[str, Any]) -> Path:
        """Create action file for dropped file."""
        item_id = item['id']
        data = item['data']

        filename = data.get('filename', 'unknown')
        source_path = Path(data.get('source_path'))
        size = data.get('size', 0)
        modified = data.get('modified', '')

        # Copy file to vault
        copied = False
        dest_path = None
        if source_path.exists():
            try:
                # Create attachments folder
                attachments_dir = self.vault_path / "Attachments"
                attachments_dir.mkdir(parents=True, exist_ok=True)

                dest_path = attachments_dir / filename
                shutil.copy2(source_path, dest_path)
                copied = True
            except Exception as e:
                self.logger.error(f"Could not copy file: {e}")

        # Create markdown file
        action_filename = f"FILE_{item_id}.md"
        action_filepath = self.needs_action / action_filename

        # Detect file type
        ext = source_path.suffix.lower()
        file_type = self._get_file_type(ext)

        content = f"""---
type: file_drop
filename: {filename}
size: {size}
modified: {modified}
file_type: {file_type}
copied: {copied}
attachment_path: {dest_path if dest_path else 'N/A'}
priority: medium
status: pending
---

# File Dropped: {filename}

## File Information
- **Type:** {file_type}
- **Size:** {size} bytes
- **Modified:** {modified}
- **Source:** {source_path}

## Suggested Actions
- [ ] Review file content
- [ ] Determine processing needed
- [ ] Execute appropriate action

## Notes
{self._get_file_notes(file_type, filename)}
"""

        action_filepath.write_text(content, encoding='utf-8')

        # Optionally remove from drop folder after copying
        if copied:
            try:
                source_path.unlink()
                self.logger.info(f"Removed {filename} from drop folder")
            except Exception as e:
                self.logger.warning(f"Could not remove from drop folder: {e}")

        return action_filepath

    def _get_file_type(self, ext: str) -> str:
        """Get human-readable file type."""
        types = {
            '.pdf': 'PDF Document',
            '.doc': 'Word Document',
            '.docx': 'Word Document',
            '.xls': 'Excel Spreadsheet',
            '.xlsx': 'Excel Spreadsheet',
            '.txt': 'Text File',
            '.md': 'Markdown File',
            '.jpg': 'Image (JPEG)',
            '.jpeg': 'Image (JPEG)',
            '.png': 'Image (PNG)',
            '.mp3': 'Audio File',
            '.mp4': 'Video File',
            '.zip': 'ZIP Archive',
            '.csv': 'CSV File'
        }
        return types.get(ext.lower(), f'{ext} File')

    def _get_file_notes(self, file_type: str, filename: str) -> str:
        """Get processing notes based on file type."""
        if 'PDF' in file_type or 'Word' in file_type:
            return "Document file - review content and extract key information."
        elif 'Excel' in file_type or 'CSV' in file_type:
            return "Data file - may contain transactions or records to process."
        elif 'Image' in file_type:
            return "Image file - may contain text or visual information."
        elif 'Archive' in file_type:
            return "Archive file - extract contents before processing."
        else:
            return "Review file and determine appropriate processing action."

    def run(self):
        """Run watcher with continuous monitoring."""
        self.logger.info(f"Starting FileSystemWatcher")
        self.logger.info(f"Watching folder: {self.watch_folder}")

        # Set up watchdog observer for continuous monitoring
        if self.daemon:
            event_handler = DropFolderHandler(self)
            self.observer = Observer()
            self.observer.schedule(event_handler, str(self.watch_folder), recursive=False)
            self.observer.start()

            self.logger.info("Watchdog observer started")

        try:
            while self.running:
                # Also do periodic checks
                self.run_once()
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info("Received interrupt signal")
        finally:
            if self.observer:
                self.observer.stop()
                self.observer.join()

        self.logger.info("FileSystemWatcher stopped")


def main():
    """Run file system watcher from command line."""
    import argparse

    parser = argparse.ArgumentParser(
        description="File System Watcher - Monitor drop folder"
    )
    parser.add_argument("--watch", type=str,
                        help="Path to folder to watch")
    parser.add_argument("--daemon", action="store_true",
                        help="Run continuously")
    parser.add_argument("--interval", type=int, default=60,
                        help="Check interval in seconds")
    parser.add_argument("--once", action="store_true",
                        help="Run once and exit")

    args = parser.parse_args()

    watcher = FileSystemWatcher(
        watch_folder=Path(args.watch) if args.watch else None,
        check_interval=args.interval,
        daemon=args.daemon
    )

    if args.once:
        count = watcher.run_once()
        print(f"Processed {count} files")
        return 0
    else:
        watcher.run()
        return 0


if __name__ == "__main__":
    sys.exit(main())
