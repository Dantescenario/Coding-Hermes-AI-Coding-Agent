from app.parser.python_parser import PythonParser


source_code = """
import os
import numpy as np


class Calculator:

    def add(self, a, b):
        return a + b


def multiply(a, b):
    return a * b
"""


parser = PythonParser()

symbols = parser.extract_symbols(
    source_code
)

for symbol in symbols:
    print(symbol)