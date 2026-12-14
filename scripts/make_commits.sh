#!/usr/bin/env bash
# DTI412 Lab 06 - creates one clean commit per lab part (Part 1 ... Part 6).
# Run ONCE from the project root (the folder containing manage.py):
#     bash scripts/make_commits.sh
set -e
[ -d .git ] || git init -b main

c() { msg="$1"; shift; git add "$@"; git commit -m "$msg"; }

# Baseline from Lab 05 (project skeleton, accounts, InternshipRequest model)
c "Lab 05 baseline: Django project and accounts app" manage.py config/__init__.py config/asgi.py config/wsgi.py accounts .gitignore
c "Ensure InternshipRequest model exists (Part 2 prerequisite)" internships/__init__.py internships/apps.py internships/models.py internships/admin.py internships/migrations

# Part 1 - Environment & DRF integration
c "Part 1: Install Django REST Framework and register rest_framework" config/settings.py requirements.txt docs/pip_freeze_snapshot.txt

# Part 2 - ModelSerializer
c "Part 2: Add InternshipRequestSerializer (ModelSerializer)" internships/serializers.py

# Part 3 - Explicit APIView
c "Part 3: Add APIView list and create handlers" internships/views_apiview.py

# Part 4 - Generic Views
c "Add DRF Serializers and Generic Views" internships/views.py

# Part 5 - URL routing & Postman testing
c "Part 5: Add API URL routes and bind them in config/urls.py" internships/urls.py config/urls.py
c "Part 5: Add Postman collection, API tests and demo data command" postman internships/tests.py internships/management scripts

# Part 6 - Submission
c "Part 6: Add README and verification log" README.md docs

git log --oneline
