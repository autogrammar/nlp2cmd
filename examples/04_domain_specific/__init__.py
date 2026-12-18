"""
NLP2CMD Use Cases - Przykłady zastosowań w różnych dziedzinach

Ten pakiet zawiera praktyczne przykłady użycia NLP2CMD w:
- IT & DevOps
- Data Science & Machine Learning
- Bioinformatyce
- Logistyce i Supply Chain
- Finansach i Tradingu
- Medycynie i Healthcare
- Edukacji
- Smart Cities & IoT
- Energetyce i Utilities
- Fizyce i symulacjach

Każdy moduł demonstruje real-world problemy i ich rozwiązania
przy użyciu hybrydowego podejścia NLP2CMD.
"""

from importlib import import_module

from nlp2cmd import __version__ as __version__

__author__ = "NLP2CMD Team"

# Read package metadata without importing or running any demo.
__all__ = [
    "bioinformatics",
    "data_science",
    "debugging",
    "devops",
    "drug_discovery",
    "education",
    "energy",
    "finance",
    "healthcare",
    "logistics",
    "physics",
    "polish_llm_integration",
    "smart_cities",
]


def __getattr__(name: str):
    if name not in __all__:
        raise AttributeError(name)
    return import_module(f".{name}", __name__)
