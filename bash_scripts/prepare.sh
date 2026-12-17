#/bin/bash
PYTHON_FILES=$(find . -name "*.py" -not -path "./.venv*" -not -path "./venv*" -not -path "./.git/*" -not -path "*/__pycache__/*")
mypy --config-file=mypy.ini $PYTHON_FILES
isort --settings-path=. $PYTHON_FILES
black --config=pyproject.toml $PYTHON_FILES
flake8 --config=".flake8" $PYTHON_FILES
read -p "Нажмите Enter для закрытия..."