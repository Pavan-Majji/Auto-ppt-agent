"""
Logging for Auto-PPT Agent (no external deps required)
"""
import logging
import sys
from datetime import datetime

# ANSI colour codes (work on most terminals without the `colorama` package)
RESET  = "\033[0m"
BOLD   = "\033[1m"
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
MAGENTA= "\033[95m"
DIM    = "\033[2m"

class AgentFormatter(logging.Formatter):
    LEVEL_COLORS = {
        logging.DEBUG:    DIM,
        logging.INFO:     CYAN,
        logging.WARNING:  YELLOW,
        logging.ERROR:    RED,
        logging.CRITICAL: BOLD + RED,
    }

    def format(self, record):
        color = self.LEVEL_COLORS.get(record.levelno, RESET)
        ts    = datetime.now().strftime("%H:%M:%S")
        level = f"{color}{record.levelname:<8}{RESET}"
        return f"{DIM}{ts}{RESET} {level} {record.getMessage()}"


def get_logger(name: str = "auto_ppt") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(AgentFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
    return logger


# ── Helper print functions used throughout the agent ─────────────────────────
def print_thought(text: str):
    print(f"\n{BOLD}{MAGENTA}🧠 THOUGHT:{RESET} {text}")

def print_action(tool: str, args: dict):
    print(f"{BOLD}{CYAN}⚡ ACTION:{RESET} {tool}({args})")

def print_observation(text: str):
    print(f"{GREEN}👁  OBSERVATION:{RESET} {text}")

def print_plan(plan: list):
    print(f"\n{BOLD}{YELLOW}📋 PLAN:{RESET}")
    for i, step in enumerate(plan, 1):
        print(f"  {i}. {step}")

def print_success(text: str):
    print(f"\n{BOLD}{GREEN}✅ {text}{RESET}")

def print_error(text: str):
    print(f"\n{BOLD}{RED}❌ {text}{RESET}")

def print_section(title: str):
    bar = "─" * 60
    print(f"\n{BOLD}{CYAN}{bar}\n  {title}\n{bar}{RESET}")
