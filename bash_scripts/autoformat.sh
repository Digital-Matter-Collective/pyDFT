#!/usr/bin/bash
PYTHON_FILES=$(find . -name "*.py" -not -path "./venv*" -not -path "./.venv*" -not -path "./.git/*" -not -path "*/__pycache__/*")
isort --settings-path=pyproject.toml $PYTHON_FILES
black --config=pyproject.toml $PYTHON_FILES
read -p "Нажмите Enter для закрытия..."