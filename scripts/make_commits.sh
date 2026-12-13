#!/usr/bin/env bash
# Creates clean, per-part commits for Lab 06.  Run ONCE from the project root:
#   bash scripts/make_commits.sh
# Then:  git remote add origin <your-repo-url> && git branch -M main && git push -u origin main
set -e
[ -d .git ] || git init -b main

c() { msg="$1"; shift; git add "$@"; git commit -m "$msg"; }

c "Initial Django project with accounts app and custom User"            manage.py config accounts .gitignore
c "Add InternshipRequest model and migrations"                          internships/__init__.py internships/apps.py internships/models.py internships/admin.py internships/migrations
c "Part 1: Install DRF, register rest_framework, add requirements"      requirements.txt docs/pip_freeze_snapshot.txt
c "Part 2: Add InternshipRequestSerializer (ModelSerializer)"           internships/serializers.py
c "Part 3: Add APIView list/create implementation"                      internships/views_apiview.py
c "Part 4: Refactor endpoints to DRF Generic Views"                     internships/views.py
c "Part 5: Add API URL routes and DRF browsable API login"              internships/urls.py
c "Add automated API tests, seed_demo command, Postman collection"      internships/tests.py internships/management postman scripts
c "Add README and verification log"                                     README.md docs
git log --oneline
