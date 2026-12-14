#!/usr/bin/env bash
# Commits the Advanced Challenges (Section 9) on top of the 9 lab commits.
# Git Bash / macOS / Linux:  bash scripts/commit_challenges.sh
set -e
c() { msg="$1"; shift; git add "$@"; git commit -m "$msg"; }

c "Challenge A and C: nested student output and start/end date validation" internships/serializers.py
c "Challenge B: filter internship requests by status query parameter"       internships/models.py internships/views.py
c "Add consistent JSON error handling and logging"                          internships/exceptions.py config/settings.py
c "Add tests, sample data and Postman requests for advanced challenges"     internships/tests.py internships/management postman
c "Document advanced challenges"                                            README.md docs scripts
git log --oneline | head -6
