#!/usr/bin/env bash
pytest -q --alluredir=reports/allure-results
echo "If you have Allure installed, run: allure serve reports/allure-results"
