#!/usr/bin/env bash
set -e

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <commit_message> <commit_hash>"
  exit 1
fi

COMMIT_MESSAGE="$1"
COMMIT_HASH="$2"

# Единственный источник версии приложения.
VERSION_FILE="pyDFT/_version.py"

# 1. Считываем, что сейчас записано в pyDFT/_version.py
# Ожидаем строку вида __version__ = "1.0-48b2050" (старый формат)
# или __version__ = "x.y.z.k-hash" (новый формат).
old_version=$(grep '__version__' "$VERSION_FILE" | sed -E 's/__version__ = "(.*)"/\1/')

echo "Старая версия: $old_version"

# 2. Пытаемся распарсить формат x.y.z.k-hash
if [[ $old_version =~ ^([0-9]+)\.([0-9]+)\.([0-9]+)\.([0-9]+)\-(.*)$ ]]; then
  x="${BASH_REMATCH[1]}"
  y="${BASH_REMATCH[2]}"
  z="${BASH_REMATCH[3]}"
  k="${BASH_REMATCH[4]}"
  old_hash="${BASH_REMATCH[5]}"
  echo "Распознан новый формат -> x=$x, y=$y, z=$z, k=$k, hash=$old_hash"
else
  # Если формат не совпал, значит, например, старый: "1.0-48b2050" или что-то иное.
  # Задаём значения по умолчанию: x=1, y=0, z=0, k=0
  x=1
  y=0
  z=0
  k=0
  echo "Считан старый формат (или не распознан). Задаём x=$x, y=$y, z=$z, k=$k"
fi

# 3. Определяем, какую часть инкрементировать.
# Если в сообщении есть [API] -> инкремент z, обнуляем k; иначе k++
commit_msg_lower=$(echo "$COMMIT_MESSAGE" | tr '[:upper:]' '[:lower:]')
if [[ "$commit_msg_lower" =~ \[api\] ]] && [[ "$commit_msg_lower" =~ \[stage\] ]]; then
  z=$((z + 1))
  y=$((y + 1))
  k=0
  echo "Обнаружено и [API], и [STAGE] => z=$z, y=$y, k=0"
elif [[ "$commit_msg_lower" =~ \[api\] ]]; then
  z=$((z + 1))
  k=0
  echo "Обнаружено [API], z=$z, k=0"
elif [[ "$commit_msg_lower" =~ \[stage\] ]]; then
  y=$((y + 1))
  k=0
  echo "Обнаружено [STAGE], y=$y, k=0"
else
  k=$((k + 1))
  echo "Обычный коммит, k=$k"
fi

# 4. Формируем новую версию и записываем в единый файл версии.
new_version="${x}.${y}.${z}.${k}-${COMMIT_HASH}"
echo "Новая версия: $new_version"

echo "__version__ = \"$new_version\"" > "$VERSION_FILE"
