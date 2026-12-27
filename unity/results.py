"""Prints a summary of Logs/tests.xml: python results.py"""
import os
import xml.etree.ElementTree as ET

root = ET.parse(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Logs", "tests.xml")).getroot()
print(f"{root.get('passed')} passed, {root.get('failed')} failed")
for case in root.iter("test-case"):
    if case.get("result") == "Failed":
        message = case.find("failure/message")
        print("FAILED", case.get("name"), "|", " ".join((message.text or "").split())[:200])
