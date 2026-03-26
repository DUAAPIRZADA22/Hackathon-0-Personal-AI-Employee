#!/usr/bin/env python3
"""
Base Watcher - Abstract template for all watchers.

All watchers should inherit from BaseWatcher and implement:
- check_for_updates(): Return list of new items
- create_action_file(item): Create .md file in Needs_Action

Usage:
    class MyWatcher(BaseWatcher):
        def check_for_updates(self):
            # Your implementation
            return items

        def create_action_file(self, item):
            # Your implementation
            return filepath

    watcher = MyWatcher(vault_path="/path/to/vault")
    watcher.run()
"""

import os
import sys
import time
import signal
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load environment variables
ENV_FILE = Path(__file__).parent.parent / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Configuration
PROJECT_ROOT = Path(__file__).parent.parent
VAULT_ROOT = PROJECT_ROOT / "AI_Employee_Vault"
NEEDS_ACTION_DIR = VAULT_ROOT / "Needs_Action"
LOG_DIR = PROJECT_ROOT / "logs"

# Setup logging
LOG_DIR.mkdir(parents=True, exist_ok=True)


class BaseWatcher(ABC):
    """
    Abstract base class for all watchers.

    Watchers monitor external sources (email, WhatsApp, files, etc.)
    and create action files in the Needs_Action folder.
    """

    def __init__(
        self,
        vault_path: Path = VAULT_ROOT,
        check_interval: int = 60,
        name: str = None,
        daemon: bool = False
    ):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        self.name = name or self.__class__.__name__
        self.daemon = daemon
        self.running = True

        # Setup logging
        self.logger = logging.getLogger(self.name)
        self.logger.setLevel(logging.INFO)

        # File handler
        log_file = LOG_DIR / f"{self.name.lower()}.log"
        handler = logging.FileHandler(log_file, encoding='utf-8')
        handler.setFormatter(logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s'
        ))
        self.logger.addHandler(handler)

        # Console handler
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter(
            '[%(levelname)s] %(message)s'
        ))
        self.logger.addHandler(console)

        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.running = False

    @abstractmethod
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new updates/items.

        Returns:
            List of items to process. Each item should be a dict
            with at least: {'id': unique_id, 'data': item_data}
        """
        pass

    @abstractmethod
    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create an action file in Needs_Action folder.

        Args:
            item: Item dict from check_for_updates()

        Returns:
            Path to created file, or None if failed
        """
        pass

    def is_already_processed(self, item_id: str) -> bool:
        """Check if item has already been processed."""
        # Check if action file exists
        pattern = f"*{item_id}*"
        existing = list(self.needs_action.glob(pattern))
        return len(existing) > 0

    def process_item(self, item: Dict[str, Any]) -> bool:
        """Process a single item."""
        item_id = item.get('id', 'unknown')

        # Skip if already processed
        if self.is_already_processed(item_id):
            self.logger.debug(f"Item {item_id} already processed, skipping")
            return False

        # Create action file
        try:
            filepath = self.create_action_file(item)
            if filepath:
                self.logger.info(f"Created action file: {filepath.name}")
                return True
            else:
                self.logger.warning(f"Failed to create action file for {item_id}")
                return False
        except Exception as e:
            self.logger.error(f"Error processing item {item_id}: {e}")
            return False

    def run_once(self) -> int:
        """Run one check cycle. Returns number of items processed."""
        self.logger.debug("Checking for updates...")

        try:
            items = self.check_for_updates()
            processed = 0

            for item in items:
                if self.process_item(item):
                    processed += 1

            if processed > 0:
                self.logger.info(f"Processed {processed} new items")
            else:
                self.logger.debug("No new items to process")

            return processed

        except Exception as e:
            self.logger.error(f"Error in check cycle: {e}")
            return 0

    def run(self):
        """Main run loop - checks for updates continuously."""
        self.logger.info(f"Starting {self.name}")
        self.logger.info(f"Check interval: {self.check_interval} seconds")
        self.logger.info(f"Vault: {self.vault_path}")

        while self.running:
            try:
                self.run_once()

                # Sleep until next check
                for _ in range(self.check_interval):
                    if not self.running:
                        break
                    time.sleep(1)

            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
                if not self.daemon:
                    raise
                time.sleep(60)  # Wait before retrying

        self.logger.info(f"{self.name} stopped")

    def stop(self):
        """Stop the watcher."""
        self.running = False


# Convenience function for running watchers from command line
def run_watcher(watcher_class, **kwargs):
    """Run a watcher from command line."""
    import argparse

    parser = argparse.ArgumentParser(
        description=f"Run {watcher_class.__name__}"
    )
    parser.add_argument("--once", action="store_true",
                        help="Run once and exit")
    parser.add_argument("--daemon", action="store_true",
                        help="Run continuously as daemon")
    parser.add_argument("--interval", type=int, default=60,
                        help="Check interval in seconds")
    parser.add_argument("--vault", type=str,
                        default=str(VAULT_ROOT),
                        help="Path to vault")

    args = parser.parse_args()

    # Create watcher
    watcher = watcher_class(
        vault_path=Path(args.vault),
        check_interval=args.interval,
        daemon=args.daemon
    )

    if args.once:
        # Run once and exit
        count = watcher.run_once()
        print(f"Processed {count} items")
        return 0 if count >= 0 else 1
    else:
        # Run continuously
        watcher.run()
        return 0


if __name__ == "__main__":
    print("Base Watcher - This is an abstract class")
    print("Inherit from BaseWatcher to create your own watcher")
    print("\nExample:")
    print("  class MyWatcher(BaseWatcher):")
    print("      def check_for_updates(self):")
    print("          return []")
    print("      def create_action_file(self, item):")
    print("          return None")
