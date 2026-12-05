import re

REGEX_NUM = re.compile(r"\d+")
REGEX_WHITESPACE = re.compile(r"\s+")
REGEX_ALPHA_OR_NUM = re.compile(r"[a-zA-Z\d]+")
REGEX_ALPHA_OR_WHITESPACE = re.compile(r"[a-zA-Z\s]+")
