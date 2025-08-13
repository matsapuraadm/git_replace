import os
import tempfile
from git import Repo

# Входные данные
repos = [
    "ssh://git@repo-name1.git",
    "ssh://git@repo-name1.git2.git"

    
]
old_value = "1.6.162"
new_value = "1.7.11"
target_file = "pom.xml"
commit_message = f"Replace '{old_value}' with '{new_value}'"

# Временная папка для работы
work_dir = tempfile.mkdtemp()

for repo_url in repos:
    repo_name = os.path.splitext(os.path.basename(repo_url))[0]
    repo_path = os.path.join(work_dir, repo_name)

    print(f"=== Обработка репозитория {repo_name} ===")
    repo = Repo.clone_from(repo_url, repo_path)

    for branch in repo.remote().refs:
        branch_name = branch.name.replace("origin/", "")

        if branch_name.startswith("HEAD") or branch_name == "":
            continue

        print(f"  → Ветка: {branch_name}")
        # Создаём локальную ветку из удалённой
        repo.git.checkout("-B", branch_name, f"origin/{branch_name}")

        file_path = os.path.join(repo_path, target_file)
        if not os.path.exists(file_path):
            print(f"    Файл {target_file} не найден, пропуск")
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        if old_value not in content:
            print(f"    '{old_value}' не найдено, пропуск")
            continue

        content = content.replace(old_value, new_value)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        repo.git.add(target_file)
        repo.index.commit(commit_message)
        repo.git.push("origin", branch_name)  # пушим изменения

        print(f"    Изменение закоммичено и отправлено")

print("\nГотово!")
